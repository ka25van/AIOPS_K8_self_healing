import requests
from backend.data_layer.database import init_db
from backend.data_layer.incident_repository import save_incident
from backend.data_layer.incident_repository import get_all_incidents


PROMETHEUS_URL = "http://localhost:9090"

init_db()


def query_prometheus(query):
    url = f"{PROMETHEUS_URL}/api/v1/query"
    response = requests.get(url, params={"query": query})
    return response.json()


def detect_pod_failures():
    query = 'kube_pod_container_status_waiting_reason'
    data = query_prometheus(query)

    incidents = []

    for item in data["data"]["result"]:
        reason = item["metric"].get("reason")
        pod = item["metric"].get("pod")
        namespace = item["metric"].get("namespace")

        if reason in ["ImagePullBackOff", "CrashLoopBackOff"]:
            incidents.append({
                "type": "PodFailure",
                "pod": pod,
                "namespace": namespace,
                "reason": reason,
                "severity": "CRITICAL"
            })

    return incidents


def detect_deployment_issues():
    query = 'kube_deployment_status_replicas_unavailable'
    data = query_prometheus(query)

    incidents = []

    for item in data["data"]["result"]:
        value = float(item["value"][1])
        deployment = item["metric"].get("deployment")

        if value > 0:
            incidents.append({
                "type": "DeploymentUnavailable",
                "deployment": deployment,
                "unavailable_replicas": int(value),
                "severity": "HIGH"
            })

    return incidents


def run_detection():
    pod_issues = detect_pod_failures()
    deployment_issues = detect_deployment_issues()

    return pod_issues + deployment_issues

incidents = run_detection()
print(get_all_incidents())

if incidents:
    print("🚨 INCIDENTS DETECTED:")
    for incident in incidents:
        print(incident)
        save_incident(incident)
else:
    print("✅ No incidents detected.")

if __name__ == "__main__":
    incidents = run_detection()

    if incidents:
        print("🚨 INCIDENTS DETECTED:")
        for incident in incidents:
            print(incident)
    else:
        print("✅ No incidents detected.")