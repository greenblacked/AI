# Platform controls

Read this when mapping a runner class from `SKILL.md` to the setting that enforces it. Setting names below were checked on 2026-12-07 against the GitHub docs and GitLab docs sources; confirm the rest in the current documentation for your product version before changing a fleet.

## Contents

- [GitHub Actions](#github-actions)
- [GitLab Runner](#gitlab-runner)
- [Jenkins](#jenkins)
- [Cross-platform checks](#cross-platform-checks)

## GitHub Actions

| Need | Control |
| --- | --- |
| One job per runner | `./config.sh --ephemeral` at registration, or just-in-time runners from the REST API (`generate-jitconfig`) |
| Restrict who can use a runner | Runner group repository access list |
| Keep public repositories off a pool | Runner group setting "Allow public repositories", off by default; leave it off |
| Fork pull request approval | Repository Actions setting requiring approval for outside contributors |

Persistence between jobs is the property to defeat: GitHub-hosted runners start clean for each job, self-hosted ones do not unless you build that. An ephemeral registration is removed after one job but does not wipe the machine, so recreate it.

## GitLab Runner

| Need | Control |
| --- | --- |
| Run only on protected refs | Runner setting "Protected" |
| Stop untagged jobs landing on a deploy pool | Clear "Run untagged jobs" on that runner |
| Limit to projects | Project or group runners instead of instance-wide shared runners |
| Avoid host sharing | Do not use the shell executor for mixed-trust work: it runs jobs as the runner user on the host |
| Privileged Docker | Only on isolated, ephemeral VMs, with dedicated runners limited to protected branches |
| One build per autoscaled VM | `MaxBuilds = 1` for docker-machine, `max_use_count = 1` for the instance and docker-autoscaler executors; the Docker Machine executor is deprecated, so prefer the autoscaler executors |
| Shared cache volume | Use separate cache volumes per trust class; an unprotected-branch job writing a shared cache can poison protected jobs |

Mind `GIT_STRATEGY: fetch` on persistent runners: it reuses the checkout directory, so it is only acceptable when every user of that runner is trusted.

## Jenkins

- Set "Number of executors" on the built-in node to 0 so builds run on agents, not next to the controller.
- Use per-build agents (cloud or Kubernetes) for untrusted jobs.
- Do not let agents hold credentials beyond the job's own bindings.
- To drain an agent, mark the node temporarily offline.

## Cross-platform checks

```bash
# On a runner host: who runs jobs, and is a Docker socket reachable?
id
ls -l /var/run/docker.sock
# Runner services and their users
ps -eo user,pid,cmd | grep -Ei 'runner|agent' | grep -v grep
# Leftover workspaces from earlier jobs
ls -la "$HOME" 2>/dev/null
```

Any leftover workspace from a previous job on a pool that should be ephemeral is itself the finding.
