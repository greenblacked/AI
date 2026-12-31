# Pod Security Admission reference

Paraphrased from the Kubernetes documentation (Pod Security Admission, Pod Security Standards, and the two tasks on enforcing standards with namespace labels and with the admission controller). Check the page for your cluster's version before relying on a detail; the standards and the configuration API have changed across releases.

## Labels

Per namespace, one label per mode:

- `pod-security.kubernetes.io/<mode>: <level>` where mode is `enforce`, `audit` or `warn`, and level is `privileged`, `baseline` or `restricted`.
- `pod-security.kubernetes.io/<mode>-version: <version>`, optional, a Kubernetes minor version such as `v1.XX` or `latest`. Without it the policy tracks the latest version.

What each mode does: enforce rejects the Pod; audit lets it through and adds an annotation to the audit event; warn lets it through and returns a warning to the user. A namespace may use all three at different levels.

Audit and warn also apply to workload resources (Deployments, Jobs and similar). Enforce applies to Pods only.

Useful queries:

```bash
kubectl get namespaces --selector='!pod-security.kubernetes.io/enforce'
kubectl label --dry-run=server --overwrite ns --all \
  pod-security.kubernetes.io/enforce=baseline \
  pod-security.kubernetes.io/enforce-version="$VERSION"
```

## Cluster configuration

Defaults and exemptions live in an `AdmissionConfiguration` passed to the API server (self-managed clusters; managed offerings expose their own settings):

```yaml
apiVersion: apiserver.config.k8s.io/v1
kind: AdmissionConfiguration
plugins:
  - name: PodSecurity
    configuration:
      apiVersion: pod-security.admission.config.k8s.io/v1
      kind: PodSecurityConfiguration
      defaults:
        enforce: "baseline"
        enforce-version: "latest"
        audit: "restricted"
        audit-version: "latest"
        warn: "restricted"
        warn-version: "latest"
      exemptions:
        usernames: []
        runtimeClasses: []
        namespaces: []
```

The `v1` configuration API needs Kubernetes 1.25 or later; older clusters use `v1beta1` (1.23 and 1.24). The values above are an example of a reasonable cluster default, not the documented default, which is `privileged` for every mode. Exempt requests skip enforce, audit and warn entirely. Updates that change only metadata (apart from seccomp or AppArmor annotations), `activeDeadlineSeconds` or tolerations skip the checks.

## What the levels ask for

Baseline blocks: host namespaces (`hostNetwork`, `hostPID`, `hostIPC`), privileged containers, hostPath volumes, host ports (recommended disallowed), capabilities beyond a short allowed list, and an explicitly `Unconfined` seccomp profile.

Restricted adds: `runAsNonRoot: true`, no `runAsUser: 0`, `allowPrivilegeEscalation: false`, all capabilities dropped (only `NET_BIND_SERVICE` may be added back), a seccomp profile of `RuntimeDefault` or `Localhost`, and volumes limited to configMap, csi, downwardAPI, emptyDir, ephemeral, persistentVolumeClaim, projected and secret.

## A compliant container

```yaml
spec:
  securityContext:
    runAsNonRoot: true
    seccompProfile:
      type: RuntimeDefault
  containers:
    - name: app
      securityContext:
        allowPrivilegeEscalation: false
        capabilities:
          drop: ["ALL"]
```

If the image's user is named rather than numeric, the kubelet cannot prove it is non-root: set a numeric `runAsUser` (not 0) or rebuild the image with a numeric `USER`. Init containers and sidecars injected by a mesh or an operator are checked too; configure the injector, not only your own spec.

## Reading a violation

Messages name the field and the level, for example that `allowPrivilegeEscalation != false`, `unrestricted capabilities`, `runAsNonRoot != true` or `seccompProfile` is unset, followed by the container name. Fix by the field named, then re-run the server-side dry run. A rejected Pod shows as a `FailedCreate` event on the owning ReplicaSet, StatefulSet, DaemonSet or Job.
