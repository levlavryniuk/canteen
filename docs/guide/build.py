import html
import pathlib
import svgs

ROOT = pathlib.Path(__file__).resolve().parents[2]


def code(path, start=1, end=None, marks=(), label=None):
    lines = (ROOT / path).read_text().rstrip("\n").split("\n")
    end = end or len(lines)
    numbered = {}
    cursor = start
    for sub, n in marks:
        for i in range(cursor, end + 1):
            if sub in lines[i - 1]:
                numbered[i] = n
                cursor = i
                break
        else:
            raise SystemExit(f"mark not found: {sub!r} in {path}")
    rows = ""
    for i in range(start, end + 1):
        text = html.escape(lines[i - 1]) or " "
        mk = f'<span class="mk">{numbered[i]}</span>' if i in numbered else ""
        rows += f'<div class="ln{" hl" if i in numbered else ""}"><span>{text}</span>{mk}</div>'
    cap = label or f"{path}" + ("" if (start == 1 and end == len(lines)) else f"  (lines {start} to {end})")
    return f'<div class="codeblock"><div class="cap"><b>{html.escape(cap)}</b></div><pre>{rows}</pre></div>'


def out(title, text):
    rows = "".join(f'<div class="ln"><span>{html.escape(l) or " "}</span></div>' for l in text.strip("\n").split("\n"))
    return f'<div class="codeblock out"><div class="cap"><b>{html.escape(title)}</b></div><pre>{rows}</pre></div>'


def notes(*items):
    return '<ol class="notes">' + "".join(f"<li><div>{i}</div></li>" for i in items) + "</ol>"


def box(kind, title, body):
    return f'<div class="box {kind}"><div class="t">{title}</div>{body}</div>'


def fig(svg, caption="", size=""):
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return f'<figure class="{size}">{svg}{cap}</figure>'


def table(head, rows):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"


P = []

P.append(f'''<section class="cover">
<h1>Canteen<br>on kind</h1>
<p class="sub">Terraform and Kubernetes, explained from the files in this repository. Written for someone who already knows Docker and Compose.</p>
{svgs.cover()}
<div class="foot">DevOps final project. Demo on 3 December.<br>Every code block in this guide is copied from the repo by a script.</div>
</section>''')

P.append('''<section>
<h2 style="border-top-color:var(--ink)">How to read this</h2>
<p class="lead">You know Docker and Compose. That is enough to start. The guide builds from there to Terraform and Kubernetes, and every example is a file from this project.</p>
<p>Code blocks show the real file with numbered markers on the right. The numbers match the notes under the block. Where a block shows only some lines, the caption says which.</p>
<p>The project has four moving parts. You do not need to memorise them in order, but you should be able to say what each one does in a sentence:</p>
<div class="toc">
<div><b>Docker</b><span>builds the canteen image and runs the kind nodes. You know this one.</span></div>
<div><b>kind</b><span>turns four Docker containers into a Kubernetes cluster on your laptop.</span></div>
<div><b>Terraform</b><span>creates that cluster from code, and can destroy it and recreate it the same way.</span></div>
<div><b>Kubernetes</b><span>keeps two canteen pods running, spread over nodes, and routes traffic to the healthy ones.</span></div>
</div>
<h3>Contents</h3>
<div class="toc">
<div><b>The stack</b><span>One picture of what runs on what, and which tool creates which layer.</span></div>
<div><b>From Compose</b><span>Every Compose idea mapped to its Kubernetes equivalent, plus the three ideas that are new.</span></div>
<div><b>Terraform</b><span>The workflow, the four files in <code>terraform/</code>, state, and how to read a plan.</span></div>
<div><b>Kubernetes</b><span>The cluster, then every field of every manifest in <code>k8s/</code>.</span></div>
<div><b>kind</b><span>How nodes can be containers, how images get in, and how it differs from minikube.</span></div>
<div><b>The demo</b><span>What happens during each failure, the measured numbers, and a script to follow.</span></div>
<div><b>Questions</b><span>The ones the lecturer is likely to ask, with answers.</span></div>
<div><b>Cheat sheet</b><span>The commands on one page.</span></div>
</div>
</section>''')

P.append(f'''<section class="chapter">
<h2>The stack in one picture</h2>
<p class="lead">Four layers sit on top of each other. Two tools build them, and each tool owns a different layer.</p>
{fig(svgs.layers(), "Terraform stops at the cluster. It does not deploy the app. That is the job of scripts/deploy.sh.", "sm")}
<p>Docker is the base. kind asks Docker to start four containers from the image <code>kindest/node</code>. Each of those containers runs a full Kubernetes node inside it: a kubelet, a container runtime, and the networking pieces. To Kubernetes they look like four machines. To Docker they are four ordinary containers, and you can see them with <code>docker ps</code>.</p>
<p>Terraform creates the kind layer and the Kubernetes layer in one step, because creating a kind cluster does both. After <code>terraform apply</code> you have an empty cluster. <code>scripts/deploy.sh</code> then builds the canteen image, copies it into the nodes, and applies the YAML files in <code>k8s/</code>.</p>
{table(["Command", "Tool", "What it creates", "Evidence in the repo"], [
 ["<code>terraform apply</code>", "Terraform", "the 4-node kind cluster", "<code>docs/evidence/terraform-apply.txt</code>"],
 ["<code>scripts/deploy.sh</code>", "docker, kind, kubectl", "image, Secret, ConfigMap, Service, Deployment, PDB", "<code>kubectl get all</code>"],
 ["<code>scripts/failover.sh</code>", "kubectl, docker", "a failure, plus a measurement", "<code>docs/evidence/failover-*.txt</code>"],
 ["<code>terraform destroy</code>", "Terraform", "nothing: it removes the cluster", "<code>docs/evidence/terraform-destroy.txt</code>"]])}
<p><strong>In one sentence:</strong> Terraform builds the place where the app runs, Kubernetes keeps the app running there, and kind makes the place fit on a laptop.</p>
</section>''')

P.append(f'''<section class="chapter">
<h2>From Compose to Kubernetes</h2>
<p class="lead">Most of Kubernetes is Compose ideas under different names. This table is the shortcut.</p>
{table(["In Compose", "In Kubernetes", "In this repo"], [
 ["a <code>service</code> in compose.yml", "a <strong>Deployment</strong>", "<code>k8s/deployment.yaml</code>"],
 ["<code>deploy.replicas: 2</code>", "<code>spec.replicas: 2</code>", "same file, line 6"],
 ["<code>ports: 8080:8080</code>", "a <strong>Service</strong>", "<code>k8s/service.yaml</code>"],
 ["<code>environment:</code>", "a <strong>ConfigMap</strong>, loaded with <code>envFrom</code>", "<code>k8s/configmap.yaml</code>"],
 ["values from <code>.env</code> or secrets", "a <strong>Secret</strong>", "<code>canteen-secrets</code>, made by deploy.sh"],
 ["<code>healthcheck:</code>", "<code>readinessProbe</code> and <code>livenessProbe</code>", "deployment.yaml"],
 ["<code>mem_limit</code>, <code>cpus</code>", "<code>resources.limits</code>, and <code>requests</code> too", "deployment.yaml"],
 ["<code>restart: unless-stopped</code>", "automatic: the kubelet restarts failed containers", "nothing to write"],
 ["<code>docker compose up</code>", "<code>kubectl apply -f</code>", "scripts/deploy.sh"],
 ["<code>docker compose ps</code>", "<code>kubectl get pods</code>", ""],
 ["<code>docker compose logs</code>", "<code>kubectl logs</code>", ""],
 ["one machine", "many nodes, and a scheduler that picks one per pod", "4 nodes"]])}
<h3>Three ideas that are new</h3>
<h4>1. You describe the result, and something keeps it true</h4>
<p>In Compose you say how to start containers. In Kubernetes you say <em>"there must be 2 canteen pods"</em> and controllers inside the cluster keep checking. Delete a pod and a new one appears. Stop a node and its pods get replaced. You never write "restart it". This loop of compare and correct is called reconciliation, and it is the reason failover works at all.</p>
<h4>2. Labels connect things</h4>
<p>A Service does not know which pods to send traffic to by name. It uses a label: <em>"every pod with app=canteen"</em>. The Deployment, the PodDisruptionBudget and the spread rule all use the same trick. If you get a label wrong, nothing errors. The Service simply has no endpoints.</p>
<h4>3. Something decides where pods run</h4>
<p>With Compose the answer to "where does it run" is always "here". Kubernetes has a scheduler that looks at free memory and CPU on each node and at your rules, then picks a node. Your rule here is: spread the two canteen pods over different nodes.</p>
{box("idea", "Where Terraform fits", "<p>Terraform follows the same idea as Kubernetes, one level down. You write what should exist. The tool compares it with what does exist and changes the difference. The extra piece is a file called state, which remembers what Terraform built. Terraform is to a cluster what a compose file is to containers.</p>")}
</section>''')

TF_MAIN_MARKS = [('resource "kind_cluster"', 1), ("name ", 2), ("wait_for_ready", 3), ("kind_config", 4), ('role = "control-plane"', 5), ("container_port", 6), ('dynamic "node"', 7), ("for_each", 8)]

P.append(f'''<section class="chapter tf">
<h2>Terraform</h2>
<p class="lead">You write files that describe infrastructure. Terraform makes the world match them, and can show you what it is about to do first.</p>
{fig(svgs.tf_loop(), "Terraform compares three things: your files, its state file, and what really exists.")}
<h3>The four commands</h3>
{table(["Command", "What it does", "In this project"], [
 ["<code>terraform init</code>", "Downloads the provider plugin and writes <code>.terraform.lock.hcl</code>. Run once per checkout.", "downloads <code>tehcyx/kind</code> version 0.13.0"],
 ["<code>terraform plan</code>", "Compares files, state and reality, prints the difference, changes nothing.", "prints <em>No changes</em> when the cluster matches"],
 ["<code>terraform apply</code>", "Shows the plan, then does it. <code>-auto-approve</code> skips the question.", "created the cluster in 27 seconds on the recorded run"],
 ["<code>terraform destroy</code>", "Removes everything in the state.", "deletes the 4 containers"]])}
<p>The marks in a plan are worth knowing by heart. <code>+</code> create, <code>-</code> destroy, <code>~</code> change in place, and <code>-/+</code> destroy then create. The line <em>"No changes. Your infrastructure matches the configuration."</em> is the idempotency proof the assignment asks for: applying the same files twice does nothing the second time.</p>
{box("idea", "A real plan from this cluster", "<p>Changing <code>workers</code> from 3 to 2 and running <code>terraform plan -var workers=2</code> prints <code>kind_cluster.canteen must be replaced</code>. The kind provider cannot add or remove nodes in a running cluster, so a different shape means destroy and rebuild. I ran only the plan. The cluster was not touched.</p>")}
{box("warn", "Do not paste a full plan on a slide", "<p>The plan output for this resource includes the cluster's certificates and client key, because the provider does not mark them secret. <code>docs/evidence/terraform-destroy.txt</code> in this repo contains them. The cluster they belonged to has been destroyed, so they open nothing now, but a screenshot of a plan is still the wrong thing to share.</p>")}
</section>''')

P.append(f'''<section class="tf">
<h3 style="margin-top:0">The four files</h3>
<p>Terraform reads every <code>.tf</code> file in the directory together. The split into files is only for readability. <code>versions.tf</code> says what Terraform needs, <code>variables.tf</code> holds inputs, <code>main.tf</code> holds the resource, and <code>outputs.tf</code> holds results.</p>
<h4>versions.tf</h4>
{code("terraform/versions.tf", marks=[("required_version", 1), ("source", 2), ("version", 3)])}
{notes("Terraform itself must be 1.5 or newer. Older versions refuse to run, which stops someone using an old binary and getting odd errors.", "<code>source</code> is where the plugin comes from: <code>tehcyx</code> published a provider called <code>kind</code> on the Terraform registry. A <strong>provider</strong> is a plugin that knows how to talk to one system. This one knows how to create kind clusters. Without it Terraform has no idea what a <code>kind_cluster</code> is.", "<code>~&gt; 0.9</code> means 0.9 or newer, but below 1.0. The lock file pinned the exact version that was installed, 0.13.0, so everyone who runs <code>terraform init</code> gets the same one.")}
<h4>variables.tf</h4>
{code("terraform/variables.tf", marks=[("variable \"cluster_name\"", 1), ("default = \"canteen\"", 2), ("variable \"workers\"", 3), ("default = 3", 4)])}
{notes("A <code>variable</code> block declares an input. You refer to it elsewhere as <code>var.cluster_name</code>.", "A default means you do not have to pass anything. Override it on the command line with <code>-var workers=2</code>, or put it in a <code>terraform.tfvars</code> file.", "<code>type = number</code> makes Terraform reject <code>workers=&quot;many&quot;</code> before it does anything.", "Three workers plus one control plane gives four nodes. Two canteen pods need at least two, and a third gives somewhere to go when one dies.")}
</section>''')

P.append(f'''<section class="tf">
<h4>main.tf</h4>
{code("terraform/main.tf", marks=TF_MAIN_MARKS)}
{notes("A <code>resource</code> has a type (<code>kind_cluster</code>, from the provider) and a local name (<code>canteen</code>). Other files point at it as <code>kind_cluster.canteen</code>. There is only one resource in the whole project.", "<code>var.cluster_name</code> reads the variable. kind names its containers after the cluster, which is why you see <code>canteen-control-plane</code> and <code>canteen-worker</code> in <code>docker ps</code>.", "<code>wait_for_ready</code> makes <code>apply</code> wait until every node reports Ready. Without it Terraform would finish while Kubernetes was still starting.", "<code>kind_config</code> is the same structure as kind's own YAML config file, written as nested blocks. The <code>kind</code> and <code>api_version</code> lines inside it are kind's, not Terraform's.", "One <code>node</code> block per machine. The control-plane node is the one that runs the API server.", "<code>extra_port_mappings</code> publishes a port of that Docker container on your laptop. Container port 30080 becomes host port 30080, so <code>localhost:30080</code> reaches the cluster. It matches <code>nodePort: 30080</code> in <code>k8s/service.yaml</code>.", "<code>dynamic</code> generates blocks from a list, so the three workers are not copy and paste.", "<code>range(3)</code> is the list 0, 1, 2. Each item produces one worker node. Change <code>workers</code> and the number of nodes follows.")}
<h4>outputs.tf</h4>
{code("terraform/outputs.tf", marks=[('output "cluster_name"', 1), ("endpoint", 2)])}
{notes("An <code>output</code> is printed at the end of <code>apply</code> and readable later with <code>terraform output</code>.", "<code>endpoint</code> is the address of the Kubernetes API server, <code>https://127.0.0.1:34033</code> on the last run. kind picks a random free host port, so the number changes each time the cluster is created.")}
</section>''')

P.append(f'''<section class="tf">
<h3 style="margin-top:0">State</h3>
<p>After <code>apply</code>, Terraform writes <code>terraform.tfstate</code>: a JSON file recording that <code>kind_cluster.canteen</code> exists and what its attributes are. On the next <code>plan</code> it reads the state, asks the provider what really exists, and compares both with your files.</p>
{out("terraform state list, terraform output", """$ terraform state list
kind_cluster.canteen

$ terraform output
api_server = "https://127.0.0.1:34033"
cluster_name = "canteen\"""")}
<ul>
<li><strong>It is git-ignored</strong> because it contains the cluster's certificates and key.</li>
<li><strong>If you delete it</strong>, Terraform believes nothing exists and tries to create the cluster again. kind then fails because a cluster called <code>canteen</code> is already running. The fix is <code>terraform import</code> or deleting the cluster by hand.</li>
<li><strong>If someone changes the cluster by hand</strong>, the next <code>plan</code> shows the difference. That is called drift.</li>
<li><strong>It is local</strong> here. A team would store it in a shared backend with locking, so two people cannot apply at once.</li>
</ul>
{box("say", "Why Terraform for a laptop cluster?", "<p>Be honest about this one. <code>kind create cluster</code> would also work. Terraform adds three things the assignment wants: the cluster is defined in a reviewed file, <code>plan</code> shows changes before they happen, and <code>destroy</code> and <code>apply</code> rebuild the same thing in under a minute. It does not deploy the app, because that is Kubernetes' job and <code>kubectl apply</code> does it with less code.</p>")}
<h3>Questions you might get</h3>
<h4>What does the provider do?</h4>
<p>It is the plugin that turns a <code>kind_cluster</code> block into real actions. Terraform core only knows how to compare and order things. Providers know the APIs.</p>
<h4>What if two people run apply?</h4>
<p>With local state they would each have their own idea of what exists. That is why teams use a shared state backend with a lock. For this project there is one person and one machine.</p>
<h4>Why not create the Kubernetes objects in Terraform too?</h4>
<p>Terraform has a Kubernetes provider and could do it. It would mean the cluster and the app share one state, and a node change would try to replace the app as well. Keeping them separate is simpler and each tool does one job.</p>
<h4>Is it idempotent?</h4>
<p>Yes. Running <code>apply</code> a second time with no changes does nothing, and <code>docs/evidence/terraform-plan-no-changes.txt</code> shows it.</p>
</section>''')

P.append(f'''<section class="chapter k8s">
<h2>Kubernetes</h2>
<p class="lead">A cluster is a set of machines, one of which makes decisions. You send it YAML and it makes the world match.</p>
{fig(svgs.cluster(), "The cluster as kind builds it. Everything inside the boxes is real software running in the Docker containers.")}
<p><code>kubectl</code> talks to the API server and nothing else. The API server stores your objects in etcd. Controllers watch etcd and act. The scheduler assigns pods to nodes. Each node's <strong>kubelet</strong> then starts the containers it has been given, and <strong>kube-proxy</strong> sets up the network rules that make Services work.</p>
{out("kubectl get nodes", """NAME                    STATUS   ROLES           VERSION   INTERNAL-IP
canteen-control-plane   Ready    control-plane   v1.37.0   172.20.0.3
canteen-worker          Ready    <none>          v1.37.0   172.20.0.2
canteen-worker2         Ready    <none>          v1.37.0   172.20.0.4
canteen-worker3         Ready    <none>          v1.37.0   172.20.0.5""")}
<h3>What happens when you apply a Deployment</h3>
{fig(svgs.chain(), "Each box creates the next. You write only the first one.")}
<p>You ask for a Deployment. The Deployment creates a ReplicaSet, which creates the pods. The scheduler picks a node for each pod and the kubelet on that node runs the container. The odd suffixes in pod names come from this chain: <code>canteen-7b55bb4ff-mxmfh</code> is the Deployment name, then the ReplicaSet's hash of the pod template, then a random pod id. When you change the template (a new image tag), the hash changes, and that is how Kubernetes knows to do a rolling update.</p>
<h3>Reading any manifest</h3>
<p>Every object has the same four top-level keys. <code>apiVersion</code> and <code>kind</code> say what it is. <code>metadata</code> gives it a name. <code>spec</code> says what you want. The only thing that differs between objects is what goes inside <code>spec</code>.</p>
</section>''')

P.append(f'''<section class="k8s">
<h3 style="margin-top:0">ConfigMap and Secret</h3>
{code("k8s/configmap.yaml", marks=[("kind: ConfigMap", 1), ("CANTEEN_NAME", 2)])}
{notes("A ConfigMap is a bag of key and value pairs. It is the Kubernetes version of the <code>environment:</code> block.", "Values are strings, so the port is quoted. Without quotes YAML would read it as a number and Kubernetes would reject it.")}
<p>The Secret is not in git. <code>scripts/deploy.sh</code> creates it the first time with a random token:</p>
{out("from scripts/deploy.sh", """kubectl create secret generic canteen-secrets \\
  --from-literal=ORDER_TOKEN="$(openssl rand -hex 16)\"""")}
<p>Both are loaded into the container as environment variables by <code>envFrom</code> in the Deployment. The app reads <code>CANTEEN_NAME</code> and <code>ORDER_TOKEN</code> the same way it would under Compose.</p>
{box("warn", "A Secret is not encrypted", "<p>Kubernetes stores Secret values as base64, which is encoding, not encryption. Anyone who can read the Secret can decode it with one command. The point of a Secret is that it is a separate object with its own access rules and that it stays out of git. This is on the limitations list in the write-up.</p>")}
<h3>The Deployment</h3>
<p>This is the file with the most going on. It is shown in three pieces, then the PodDisruptionBudget.</p>
{code("k8s/deployment.yaml", 1, 18, marks=[("replicas", 1), ("strategy", 2), ("selector", 3), ("template", 4)])}
{notes("<strong>Two replicas.</strong> The smallest number that survives losing one. The Deployment keeps this many pods alive.", "<strong>Rolling update rules.</strong> <code>maxUnavailable: 0</code> means never go below two ready pods during an update. <code>maxSurge: 1</code> means one extra pod is allowed while updating. Together: start a new pod, wait until it is ready, only then stop an old one.", "<strong>Which pods are mine?</strong> The Deployment owns every pod labelled <code>app: canteen</code>.", "<strong>The pod template.</strong> Everything under <code>template</code> is the pod each replica is stamped from. Its labels must match the selector above, or the Deployment is rejected.")}
{fig(svgs.rolling(), "A rolling update with maxSurge 1 and maxUnavailable 0. There is never a moment with fewer than two ready pods.", "sm")}
</section>''')

P.append(f'''<section class="k8s">
{code("k8s/deployment.yaml", 19, 36, marks=[("topologySpreadConstraints", 1), ("maxSkew", 2), ("whenUnsatisfiable", 3), ("image: canteen", 4), ("imagePullPolicy", 5), ("envFrom", 6)])}
{notes("<strong>Spread the pods.</strong> This is the rule that makes failover real. Without it the scheduler could put both pods on one node, and losing that node would be an outage.", "<code>maxSkew: 1</code> allows the busiest node to hold at most one more matching pod than the emptiest. With two pods and four nodes, that means two pods cannot share a node while another node is empty.", "<code>DoNotSchedule</code> is the strict version. If the rule cannot be met, the pod waits as Pending instead of breaking it. The soft version, <code>ScheduleAnyway</code>, would let both land on one node in a rough moment.", "The image name is a bare <code>canteen</code>. <code>deploy.sh</code> rewrites this line to <code>canteen:&lt;timestamp&gt;</code> before applying, so each deploy has a new tag and triggers a rolling update.", "<code>IfNotPresent</code> means use the copy already on the node. The image came from <code>kind load</code>, not from a registry, so there is nothing to pull. <code>deploy.sh</code> never publishes the image anywhere.", "Load every key of the ConfigMap and the Secret as environment variables.")}
<h4>Probes</h4>
{code("k8s/deployment.yaml", 37, 48, marks=[("readinessProbe", 1), ("periodSeconds: 3", 2), ("failureThreshold: 2", 3), ("livenessProbe", 4), ("periodSeconds: 10", 5), ("failureThreshold: 3", 6)])}
{notes("<strong>Readiness:</strong> may this pod receive traffic? A pod that fails is taken out of the Service but not restarted.", "Check every 3 seconds.", "Two failures in a row mark the pod not ready. That is about 6 seconds from the first failure to removal.", "<strong>Liveness:</strong> is the process stuck? A pod that fails is killed and restarted by the kubelet.", "Check every 10 seconds.", "Three failures in a row, so about 30 seconds before a restart. It is slower on purpose: restarting is more disruptive than pausing traffic.")}
<p>Both probes call the same <code>/health</code> because the service has no dependencies that could fail. A service with a database would point readiness at a check that includes the database and keep liveness cheap. Otherwise a database blip would restart every pod, which fixes nothing.</p>
</section>''')

P.append(f'''<section class="k8s">
{code("k8s/deployment.yaml", 49, 59, marks=[("lifecycle", 1), ("sleep", 2), ("requests", 3), ("limits", 4)])}
{notes("<strong>Shutdown hook.</strong> Before a pod is stopped, Kubernetes runs this.", "Sleeping 3 seconds gives the cluster time to remove the pod from the Service. Without it a stopping pod can still receive a request or two. After the sleep, Kubernetes sends SIGTERM, and the app's handler exits immediately.", "<strong>Requests</strong> are what the scheduler reserves for the pod: 25 millicores of CPU (a fortieth of a core) and 32 MiB. They decide where it fits.", "<strong>Limits</strong> are the ceiling. Go over the memory limit and the container is killed (<code>OOMKilled</code>). Go over the CPU limit and it is slowed down, not killed.")}
<p>The numbers come from measurement. An idle canteen pod uses about 5 MiB and almost no CPU. The request sits a little above idle, so the scheduler reserves real room. The limit is 128 MiB so a bug that leaks memory is stopped long before it hurts the node.</p>
<h4>PodDisruptionBudget</h4>
{code("k8s/deployment.yaml", 61, 69, marks=[("kind: PodDisruptionBudget", 1), ("minAvailable", 2), ("selector", 3)])}
{notes("A PodDisruptionBudget limits <em>voluntary</em> removals, such as <code>kubectl drain</code>.", "At least one canteen pod must stay up. If you drain the node holding one pod while the other is down, the drain waits instead of taking the last one.", "Same label as everything else.")}
{box("idea", "Voluntary and involuntary", "<p>A drain is voluntary: you asked for it, so Kubernetes can be careful and obey the budget. A crashed node is involuntary: no budget can stop it. That is why one scenario in the demo loses no requests and the other loses some.</p>")}
<h3>The Service</h3>
{code("k8s/service.yaml", marks=[("type: NodePort", 1), ("selector", 2), ("port: 8080", 3), ("targetPort", 4), ("nodePort", 5)])}
{notes("<code>NodePort</code> opens one port on every node of the cluster. It is the simplest way in with no ingress controller.", "Send traffic to every ready pod labelled <code>app: canteen</code>.", "<code>port</code>: the Service's own port inside the cluster.", "<code>targetPort</code>: the container's port. This is the one the app listens on.", "<code>nodePort</code>: the port opened on every node. It is what the kind port mapping publishes on your laptop.")}
</section>''')

P.append(f'''<section class="k8s">
<h3 style="margin-top:0">Following a request</h3>
{fig(svgs.request_path(), "The pod IPs are from the running cluster. They are different after a restart.", "sm")}
<p>The pod on worker2 and the pod on worker3 both answer. <code>kube-proxy</code> on the control-plane container picks one of the ready pods for each connection, whichever node it is on. That is why the failover demo can point at one address and still reach whichever pod survives.</p>
{out("kubectl get pods -o wide, kubectl get endpointslices", """NAME                      READY   STATUS    IP           NODE
canteen-7b55bb4ff-mxmfh   1/1     Running   10.244.2.2   canteen-worker2
canteen-7b55bb4ff-w28mx   1/1     Running   10.244.1.2   canteen-worker3

NAME           ENDPOINTS
canteen-qx9x5  10.244.1.2,10.244.2.2""")}
<p>The endpoint list is the thing to check when a Service does not answer. It holds the IPs of the pods that are Ready right now. If it is empty, no pod passed its readiness probe, or the Service's selector matches no pod labels.</p>
<h3>Labels hold it together</h3>
{fig(svgs.labels(), "Four different objects find the same pods through the same label.")}
<h3>Statuses you will see</h3>
{table(["Status", "Meaning", "First thing to try"], [
 ["<code>Pending</code>", "no node can take it yet", "<code>kubectl describe pod</code>, read Events at the bottom"],
 ["<code>ContainerCreating</code>", "node is pulling or starting it", "wait a few seconds"],
 ["<code>ErrImageNeverPull</code> / <code>ImagePullBackOff</code>", "image is not on the node", "run <code>scripts/deploy.sh</code> again"],
 ["<code>CrashLoopBackOff</code>", "the container keeps exiting", "<code>kubectl logs &lt;pod&gt;</code>. Missing <code>ORDER_TOKEN</code> shows up here"],
 ["<code>Running</code>, READY <code>0/1</code>", "up, but readiness is failing", "check <code>/health</code>, check the probe port"],
 ["<code>Terminating</code>", "being stopped", "normal for a few seconds, then it goes"],
 ["node <code>NotReady</code>", "node stopped reporting", "<code>docker ps</code>, then <code>docker start &lt;node&gt;</code>"]])}
</section>''')

P.append(f'''<section class="chapter kind">
<h2>kind</h2>
<p class="lead">kind stands for Kubernetes IN Docker. It builds a cluster out of containers, so a laptop can hold several nodes.</p>
{out("docker ps, filtered to the cluster", """NAMES                   IMAGE                  PORTS
canteen-control-plane   kindest/node:v1.37.0   0.0.0.0:30080->30080/tcp, 127.0.0.1:34033->6443/tcp
canteen-worker          kindest/node:v1.37.0
canteen-worker2         kindest/node:v1.37.0
canteen-worker3         kindest/node:v1.37.0""")}
<p>Each of those containers runs systemd, a kubelet and containerd. The canteen pods are containers inside them, one level down. From the host you can look inside a node:</p>
{out("docker exec canteen-worker crictl ps", """CONTAINER       IMAGE           STATE     NAME
f249242f7bdda   4626fe10df5b9   Running   kindnet-cni
14245afe82bb9   d6a28daf3e6b0   Running   kube-proxy""")}
<p>That is the node's own container runtime listing its containers. A node that holds a canteen pod would show a <code>canteen</code> line as well.</p>
<h3>Getting the image into the cluster</h3>
<p>The nodes have their own image store, separate from the Docker on your laptop. An image built with <code>docker build</code> is invisible to them. <code>kind load docker-image</code> copies it into every node. This is why <code>deploy.sh</code> has the line <code>kind load docker-image "canteen:$TAG" --name "$CLUSTER"</code>, and why the Deployment uses <code>imagePullPolicy: IfNotPresent</code>: it finds the copy that was loaded and never contacts a registry.</p>
<h3>Reaching the cluster</h3>
<p>Two ports of the control-plane container are published to your laptop. The API server is on a random port (34033 above) and <code>kubectl</code> uses it. Port 30080 is the one added by <code>extra_port_mappings</code> in <code>main.tf</code>, and it is the way in for the app.</p>
<p>kind also adds a context called <code>kind-canteen</code> to your kubeconfig. You also have a <code>minikube</code> context from before. Check which is active with <code>kubectl config current-context</code> and switch with <code>kubectl config use-context kind-canteen</code>. Every script here passes the context explicitly.</p>
<h3>kind next to minikube</h3>
{table(["", "minikube (what you know)", "kind (this project)"], [
 ["create a cluster", "<code>minikube start</code>", "<code>kind create cluster</code>, or Terraform"],
 ["delete it", "<code>minikube delete</code>", "<code>kind delete cluster</code>, or <code>terraform destroy</code>"],
 ["more nodes", "<code>--nodes 3</code>", "more <code>node</code> blocks in the config"],
 ["a node is", "a container or VM", "always a Docker container"],
 ["load an image", "<code>minikube image load</code>", "<code>kind load docker-image</code>"],
 ["reach a service", "<code>minikube service</code>, or the node IP", "a port mapping to the host"],
 ["kill a node", "<code>minikube node stop</code>", "<code>docker stop &lt;node&gt;</code>"],
 ["config file", "flags", "a YAML file, here written in Terraform"]])}
{box("say", "Why kind was chosen", "<p>The cluster shape (four nodes, one published port) is plain text in <code>main.tf</code>, and a node is one Docker container, so <code>docker stop canteen-worker3</code> is a believable node failure. It also needs nothing beyond Docker.</p>")}
{box("warn", "What kind cannot show", "<p>All four nodes share your laptop's kernel, disk and power. Stopping a container is a simulation of losing a machine, not the real thing. Say so before someone asks.</p>")}
</section>''')

P.append(f'''<section class="chapter demo">
<h2>What happens during the demo</h2>
<p class="lead">Four ways to remove a backend. Three are announced and lose nothing. One is a surprise and loses requests.</p>
<h3>Deploying</h3>
{code("scripts/deploy.sh", 5, 18, marks=[("TAG=", 1), ("docker build", 2), ("kind load", 3), ("create secret", 4), ("apply -f k8s/configmap", 5), ("sed", 6), ("rollout status", 7)])}
{notes("A new tag every time, from the clock. A changed tag changes the pod template, so Kubernetes does a rolling update.", "Build the image on the laptop's Docker.", "Copy it into all four nodes.", "Create the Secret only if it is not there yet, with a random token.", "Apply the ConfigMap and the Service.", "Rewrite the image line with the new tag and apply the Deployment.", "Wait until the rollout is finished, so the script's exit means the app is up.")}
<h3>The four scenarios</h3>
{table(["Scenario", "Command", "Requests", "Failed", "Why"], [
 ["drain a worker", "<code>failover.sh drain</code>", "941", "0", "Announced. Kubernetes evicts the pod, the preStop sleep lets the Service drop it first, and the PDB keeps one pod up."],
 ["delete a pod", "<code>failover.sh pod</code>", "937", "0", "The other pod keeps serving while a replacement starts. Readiness keeps the new one out until it is ready."],
 ["rolling restart", "<code>failover.sh rollout</code>", "919", "0", "maxUnavailable 0: a new pod is ready before an old one stops."],
 ["stop a node", "<code>failover.sh kill</code>", "481", "48", "Silent. Nothing tells Kubernetes the node is gone, so it waits."]])}
<p>The script sends ten requests a second to <code>localhost:30080/health</code> and counts everything that is not a 200. The numbers are from <code>docs/evidence/</code>.</p>
{fig(svgs.timeline(), "What the node controller does after a node goes quiet.")}
<p>For the first 40 seconds after the node dies, Kubernetes still thinks it is fine. The pod on it stays in the Service, so about half the requests go to a pod that no longer exists. After the grace period the node is marked NotReady, its pod stops being Ready, and every request goes to the survivor. The measured window was about 60 seconds. Forty of those come from the default grace period. I did not measure the rest separately, so do not claim a breakdown.</p>
{box("say", "If he asks how to make that gap shorter", "<p>Lower <code>node-monitor-grace-period</code> on the controller manager from its default of 40 seconds. An earlier version of this project did that and measured about 12 seconds of failures. It was left out of the final version to keep the Terraform simple. The cost of a shorter period is more false alarms on a flaky network.</p>")}
</section>''')

P.append(f'''<section class="demo">
<h3 style="margin-top:0">A demo script</h3>
<p>Each failover run takes about 100 seconds, because the script waits 90 seconds after the failure to watch things settle. Four runs back to back would use most of your time. Start the interesting one in a second terminal and explain while it runs.</p>
{table(["Step", "Run", "What to say"], [
 ["1. Show the cluster", "<code>docker ps</code> and <code>kubectl get nodes</code>", "Four containers are four nodes. Terraform made them."],
 ["2. Show the code", "<code>cat terraform/main.tf</code> and <code>terraform -chdir=terraform plan</code>", "One resource. The plan says No changes: it is idempotent."],
 ["3. Show the app", "<code>kubectl get pods -o wide</code> and <code>curl localhost:30080/menu</code>", "Two pods on different nodes. The response includes the pod name."],
 ["4. Start the surprise", "<code>scripts/failover.sh kill</code>", "A node dies without warning. I am sending 10 requests a second."],
 ["5. While it runs", "talk through the timeline", "Kubernetes waits 40 seconds before it believes the node is gone. That is the gap."],
 ["6. Result", "read the last line of output", "48 requests failed, about 60 seconds. Then the node is restarted."],
 ["7. The graceful ones", "show <code>docs/evidence/failover-drain.txt</code> and the rollout", "Announced removals lose nothing: the PDB, preStop and rolling update rules."],
 ["8. Roll back", "<code>kubectl rollout undo deployment/canteen</code>", "Rollback is one command because Kubernetes keeps the old ReplicaSet."],
 ["9. Limits", "the single points of failure list in <code>docs/writeup.md</code>", "Orders live in memory. One control plane. One laptop."]])}
{box("warn", "Not done yet, and he will notice", "<p>The repository has no GitHub remote, so the pipeline has not run. There is no red run, no green run and no reviewed pull request to show. The assignment says a green run on main is the entry requirement. Fix this before the demo.</p>")}
</section>''')

P.append(f'''<section class="chapter">
<h2>Questions to expect</h2>
<h3 style="margin-top:2mm">Terraform</h3>
<h4>What is state, and why is it not in git?</h4>
<p>It is Terraform's record of what it created. It holds the cluster's certificates and key, so it stays local and ignored.</p>
<h4>What does <code>~&gt; 0.9</code> mean?</h4>
<p>0.9 or newer, below 1.0. The lock file fixes the exact version, 0.13.0, so installs are repeatable.</p>
<h4>Where are the credentials?</h4>
<p>There are none. kind talks to the local Docker socket. The generated cluster certificates live in state and are git-ignored.</p>
<h4>What happens if you change <code>workers</code>?</h4>
<p>The plan says the cluster must be replaced, because the provider cannot resize a running kind cluster.</p>
<h3>Kubernetes</h3>
<h4>Why two replicas?</h4>
<p>It is the minimum that survives losing one. A third would not help much on a laptop and would use memory.</p>
<h4>Why is liveness different from readiness?</h4>
<p>Readiness controls traffic and is cheap to fail: the pod stays alive. Liveness restarts the container, so it should be slower and only trip when the process is truly stuck.</p>
<h4>Why those resource numbers?</h4>
<p>An idle pod uses about 5 MiB. Requests sit just above that. Limits are a ceiling so a leak cannot take the node.</p>
<h4>What is the difference between requests and limits?</h4>
<p>Requests are for scheduling: the node must have that much free. Limits are enforced while it runs.</p>
<h4>How do you roll back?</h4>
<p><code>kubectl rollout undo deployment/canteen</code>. The old ReplicaSet is still there, so it scales it back up.</p>
<h4>Where is the state?</h4>
<p>In each pod's memory. Orders are not shared between replicas and a restart loses them. A real system would put them in a database, and that database would then be the next single point of failure.</p>
<h4>Does the cluster run an image from CI?</h4>
<p>No. The pipeline builds the Dockerfile to prove it works, and nothing is pushed to a registry. <code>deploy.sh</code> builds locally and loads the image into kind.</p>
<h3>Honest limits</h3>
<ul>
<li>Everything runs on one laptop, so node failure is simulated.</li>
<li>A silent node costs about 60 seconds of partial failure with default settings.</li>
<li>One control-plane node, and it is also where <code>localhost:30080</code> comes from.</li>
<li>The Secret is not encrypted at rest.</li>
<li>The pipeline has not run yet.</li>
</ul>
</section>''')

P.append(f'''<section class="chapter">
<h2>Cheat sheet</h2>
<div class="cols">
<div>
<h4>Terraform</h4>
{table(["", ""], [
 ["<code>terraform -chdir=terraform init</code>", "download provider"],
 ["<code>... plan</code>", "show the diff"],
 ["<code>... apply</code>", "create or change"],
 ["<code>... destroy</code>", "remove all"],
 ["<code>... output</code>", "print outputs"],
 ["<code>... state list</code>", "what it manages"],
 ["<code>... fmt -check</code>", "style check"]])}
<h4>kind and Docker</h4>
{table(["", ""], [
 ["<code>docker ps</code>", "the 4 nodes"],
 ["<code>kind get clusters</code>", "list clusters"],
 ["<code>kind load docker-image X --name canteen</code>", "copy image in"],
 ["<code>docker stop canteen-worker3</code>", "kill a node"],
 ["<code>docker start canteen-worker3</code>", "bring it back"],
 ["<code>docker exec canteen-worker crictl ps</code>", "containers in a node"]])}
</div>
<div>
<h4>kubectl</h4>
{table(["", ""], [
 ["<code>config use-context kind-canteen</code>", "pick the cluster"],
 ["<code>get nodes</code>", "node status"],
 ["<code>get pods -o wide</code>", "pods and nodes"],
 ["<code>get deploy,rs,pods</code>", "the chain"],
 ["<code>get endpointslices</code>", "who gets traffic"],
 ["<code>describe pod X</code>", "events, probes"],
 ["<code>logs deploy/canteen -f</code>", "follow logs"],
 ["<code>apply -f k8s/</code>", "apply files"],
 ["<code>rollout status deploy/canteen</code>", "wait for rollout"],
 ["<code>rollout history deploy/canteen</code>", "revisions"],
 ["<code>rollout undo deploy/canteen</code>", "roll back"],
 ["<code>rollout restart deploy/canteen</code>", "restart all"],
 ["<code>drain NODE --ignore-daemonsets</code>", "evict politely"],
 ["<code>uncordon NODE</code>", "allow pods again"],
 ["<code>get secret S -o jsonpath=... | base64 -d</code>", "read a secret"]])}
</div>
</div>
<p class="small">All kubectl commands accept <code>--context kind-canteen</code> if the active context is something else.</p>
</section>''')

html_doc = '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Canteen on kind</title><link rel="stylesheet" href="style.css"></head><body>' + "".join(P) + "</body></html>"
(pathlib.Path(__file__).parent / "guide.html").write_text(html_doc)
print("written", len(html_doc))
