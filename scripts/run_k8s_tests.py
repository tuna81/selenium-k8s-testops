#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from typing import List

NAMESPACE = "insider-tests"


def run(cmd: List[str], check: bool = True) -> subprocess.CompletedProcess:
    print(f"[cmd] {' '.join(cmd)}")
    return subprocess.run(cmd, check=check, capture_output=True, text=True)


def kubectl_apply(manifest: str) -> None:
    run(["kubectl", "apply", "-f", manifest, "-n", NAMESPACE])


def kubectl_patch_replicas(deployment: str, replicas: int) -> None:
    patch = f'{{"spec": {{"replicas": {replicas}}}}}'
    run(["kubectl", "patch", "deployment", deployment, "-p", patch, "-n", NAMESPACE])


def get_pod_names(label_selector: str) -> List[str]:
    cmd = [
        "kubectl",
        "get",
        "pods",
        "-l",
        label_selector,
        "-n",
        NAMESPACE,
        "-o",
        "jsonpath={.items[*].metadata.name}",
    ]
    result = run(cmd, check=False)
    names = result.stdout.strip().split()
    return [n for n in names if n]


def wait_for_pods_ready(label_selector: str, timeout: int = 300, interval: int = 5) -> List[str]:
    start = time.time()
    while time.time() - start < timeout:
        result = run(
            [
                "kubectl",
                "get",
                "pods",
                "-l",
                label_selector,
                "-n",
                NAMESPACE,
                "-o",
                "jsonpath={range .items[*]}{.metadata.name}:{range .status.conditions[*]}{.type}={.status};{end}{\"\\n\"}{end}",
            ],
            check=False,
        )
        lines = [l for l in result.stdout.strip().splitlines() if l]
        if lines:
            all_ready = True
            for line in lines:
                if "Ready=True" not in line:
                    all_ready = False
                    break
            if all_ready:
                return [l.split(":")[0] for l in lines]
        print(f"[wait] Pods not ready yet for selector '{label_selector}'. Retrying...")
        time.sleep(interval)
    raise TimeoutError(f"Timeout waiting for pods with selector {label_selector} to be Ready")


def wait_for_pod_running(label_selector: str, timeout: int = 300, interval: int = 5) -> str:
    start = time.time()
    while time.time() - start < timeout:
        pods = get_pod_names(label_selector)
        for pod in pods:
            status = run(
                ["kubectl", "get", "pod", pod, "-n", NAMESPACE, "-o", "jsonpath={.status.phase}"],
                check=False,
            )
            if status.stdout.strip() == "Running":
                return pod
        print(f"[wait] No running pod yet for selector '{label_selector}'. Retrying...")
        time.sleep(interval)
    raise TimeoutError(f"Timeout waiting for pod with selector {label_selector} to be Running")


def tail_logs(pod: str, lines: int = 200) -> None:
    print(f"\n===== Logs for {pod} (last {lines} lines) =====")
    run(["kubectl", "logs", pod, "-n", NAMESPACE, f"--tail={lines}"], check=False)


def exec_pytest(pod: str) -> int:
    cmd = ["kubectl", "exec", pod, "-n", NAMESPACE, "--", "pytest", "-q"]
    print(f"[exec] {' '.join(cmd)}")
    proc = subprocess.run(cmd)
    return proc.returncode


def main():
    parser = argparse.ArgumentParser(description="Run Selenium tests on Kubernetes")
    parser.add_argument("--node-count", type=int, default=1, help="Number of chrome-node replicas (1-5)")
    args = parser.parse_args()

    node_count = max(1, min(args.node_count, 5))
    print(f"[info] Using node_count={node_count}")

    for manifest in [
        "k8s/namespace.yaml",
        "k8s/deployment-chrome-node.yaml",
        "k8s/service-chrome-node.yaml",
        "k8s/deployment-test-controller.yaml",
    ]:
        kubectl_apply(manifest)

    kubectl_patch_replicas("chrome-node", node_count)

    chrome_pods = wait_for_pods_ready("app=insider-tests,component=chrome-node")
    print(f"[info] Chrome node pods Ready: {chrome_pods}")

    controller_pod = wait_for_pod_running("app=insider-tests,component=test-controller")
    print(f"[info] Test controller pod Running: {controller_pod}")

    rc = exec_pytest(controller_pod)
    print(f"[info] pytest exit code: {rc}")

    tail_logs(controller_pod)
    if chrome_pods:
        tail_logs(chrome_pods[0])

    sys.exit(rc)


if __name__ == "__main__":
    main()
