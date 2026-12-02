INK = "#1d2433"
MUTED = "#5a6376"
TF = "#6a3fc8"
K8S = "#2b62d6"
KIND = "#0b7f73"
DEMO = "#a84d08"
RULE = "#cfc8b8"

DEFS = f'''<defs>
<marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1 L9 5 L0 9 z" fill="{INK}"/></marker>
<marker id="arT" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1 L9 5 L0 9 z" fill="{TF}"/></marker>
<marker id="arK" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1 L9 5 L0 9 z" fill="{K8S}"/></marker>
</defs>'''


def t(x, y, s, size=12, weight=500, fill=INK, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>'


def box(x, y, w, h, fill, stroke, r=8, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"{d}/>'


def line(x1, y1, x2, y2, color=INK, marker="ar", both=False, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    ms = f' marker-end="url(#{marker})"' + (f' marker-start="url(#{marker})"' if both else "")
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.6"{ms}{d}/>'


def svg(w, h, body):
    return f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">{DEFS}{body}</svg>'


def cover():
    rows = [("#6a3fc8", 0), ("#2b62d6", 1), ("#0b7f73", 2), ("#a84d08", 3)]
    b = ""
    for i, (c, k) in enumerate(rows):
        y = 20 + i * 34
        b += f'<rect x="{-40 + k*0}" y="{y}" width="{520 + i*70}" height="22" rx="11" fill="{c}" opacity="0.92"/>'
    return f'<svg viewBox="0 0 800 170" xmlns="http://www.w3.org/2000/svg">{b}</svg>'


def layers():
    b = ""
    items = [
        ("Your app", "2 canteen pods and a Service  (k8s/*.yaml)", "#e6edfb", K8S),
        ("Kubernetes", "control plane, scheduler, a kubelet on every node", "#d3e0f8", K8S),
        ("kind", "4 Docker containers that pretend to be machines", "#e1f3f0", KIND),
        ("Docker on your laptop", "the same Docker you already use", "#ece8dd", MUTED),
    ]
    for i, (a, s, f, c) in enumerate(items):
        y = i * 72
        b += box(0, y, 400, 62, f, c)
        b += t(18, y + 27, a, 15, 700, c)
        b += t(18, y + 48, s, 11.5, 400, INK)
    b += f'<path d="M412 6 h10 v52 h-10" fill="none" stroke="{K8S}" stroke-width="1.6"/>'
    b += t(432, 26, "put there by", 11.5, 400, MUTED) + t(432, 43, "scripts/deploy.sh", 12.5, 700, K8S) + t(432, 59, "docker build, kind load,", 11, 400, MUTED) + t(432, 74, "kubectl apply", 11, 400, MUTED)
    b += f'<path d="M412 78 h10 v124 h-10" fill="none" stroke="{TF}" stroke-width="1.6"/>'
    b += t(432, 126, "created by", 11.5, 400, MUTED) + t(432, 143, "terraform apply", 12.5, 700, TF) + t(432, 159, "one kind_cluster resource", 11, 400, MUTED)
    b += f'<path d="M412 222 h10 v58 h-10" fill="none" stroke="{MUTED}" stroke-width="1.6"/>'
    b += t(432, 246, "already running", 11.5, 400, MUTED) + t(432, 263, "docker ps shows it", 11, 400, MUTED)
    return svg(640, 284, b)


def tf_loop():
    b = ""
    b += box(0, 24, 170, 70, "#efe9fb", TF) + t(85, 52, "terraform/*.tf", 13, 700, TF, "middle") + t(85, 72, "what you want", 11, 400, INK, "middle")
    b += box(255, 24, 170, 70, "#fff", INK) + t(340, 52, "plan / apply", 13, 700, INK, "middle") + t(340, 72, "work out the difference", 11, 400, INK, "middle")
    b += box(510, 24, 170, 70, "#e1f3f0", KIND) + t(595, 52, "the real world", 13, 700, KIND, "middle") + t(595, 72, "Docker containers, via kind", 11, 400, INK, "middle")
    b += box(255, 150, 170, 62, "#ece8dd", MUTED) + t(340, 176, "terraform.tfstate", 13, 700, INK, "middle") + t(340, 195, "what Terraform remembers", 11, 400, INK, "middle")
    b += line(172, 59, 253, 59, TF, "arT")
    b += line(427, 59, 508, 59, INK, "ar")
    b += line(340, 148, 340, 96, INK, "ar", both=True)
    b += t(350, 124, "read, then updated", 10.5, 400, MUTED)
    b += f'<path d="M595 96 V130 H430" fill="none" stroke="{KIND}" stroke-width="1.6" stroke-dasharray="4 3" marker-end="url(#ar)"/>'
    b += t(520, 146, "plan looks at what exists", 10.5, 400, MUTED)
    b += t(212, 48, "read", 10.5, 400, MUTED, "middle") + t(466, 48, "change", 10.5, 400, MUTED, "middle")
    return svg(680, 224, b)


def cluster():
    b = box(0, 0, 680, 96, "#e6edfb", K8S)
    b += t(16, 24, "canteen-control-plane", 13, 700, K8S) + t(172, 24, "a Docker container. Runs the cluster's brain.", 11, 400, MUTED)
    comps = [("kube-apiserver", "every kubectl call"), ("etcd", "stores all objects"), ("scheduler", "picks a node for a pod"), ("controller-manager", "makes reality match YAML")]
    for i, (n, s) in enumerate(comps):
        x = 16 + i * 164
        b += box(x, 38, 152, 46, "#fff", K8S, 6) + t(x + 76, 58, n, 11.5, 700, INK, "middle") + t(x + 76, 74, s, 9.5, 400, MUTED, "middle")
    nodes = [("canteen-worker", None), ("canteen-worker2", "canteen-…mxmfh"), ("canteen-worker3", "canteen-…w28mx")]
    for i, (n, pod) in enumerate(nodes):
        x = i * 232
        b += line(x + 108, 98, x + 108, 128, K8S, "arK", both=True)
        b += box(x, 130, 216, 170, "#e1f3f0", KIND)
        b += t(x + 12, 152, n, 12.5, 700, KIND) + t(x + 12, 168, "a Docker container", 9.5, 400, MUTED)
        for j, c in enumerate(["kubelet", "kube-proxy", "containerd"]):
            b += box(x + 12 + j * 66, 178, 62, 24, "#fff", KIND, 5) + t(x + 43 + j * 66, 194, c, 9.2, 600, INK, "middle")
        if pod:
            b += box(x + 12, 216, 192, 68, "#fff", K8S, 8) + t(x + 22, 236, "pod", 10, 700, K8S) + t(x + 22, 254, pod, 10.5, 600, INK) + t(x + 22, 272, "container: canteen  (bun)", 9.5, 400, MUTED)
        else:
            b += box(x + 12, 216, 192, 68, "none", RULE, 8, "4 3") + t(x + 108, 254, "no canteen pod right now", 10, 400, MUTED, "middle")
    b += t(0, 322, "Pod placement is an example: Kubernetes decides it and it changes when pods restart.", 10, 400, MUTED)
    return svg(680, 332, b)


def chain():
    b = ""
    xs = [0, 140, 280, 420, 560]
    labels = [("Deployment", "canteen", "#e6edfb", K8S), ("ReplicaSet", "canteen-7b55bb4ff", "#e6edfb", K8S), ("Pods", "…-mxmfh  …-w28mx", "#e6edfb", K8S), ("Node", "chosen by scheduler", "#e1f3f0", KIND), ("Container", "started by kubelet", "#e1f3f0", KIND)]
    caps = ["you write this", "made by the Deployment", "made by the ReplicaSet", "scheduler fills in the node", "kubelet runs it"]
    for i, ((a, s, f, c), x) in enumerate(zip(labels, xs)):
        b += box(x, 10, 120, 62, f, c) + t(x + 60, 34, a, 12.5, 700, c, "middle") + t(x + 60, 54, s, 9.4, 500, INK, "middle")
        b += t(x + 60, 92, caps[i], 9.6, 400, MUTED, "middle")
        if i < 4:
            b += line(x + 122, 41, x + 138, 41, INK)
    return svg(680, 104, b)


def labels():
    b = ""
    b += box(300, 20, 200, 52, "#fff", K8S) + t(400, 42, "pod canteen-…-mxmfh", 11.5, 700, INK, "middle") + t(400, 60, "labels:  app = canteen", 10.5, 500, K8S, "middle")
    b += box(300, 100, 200, 52, "#fff", K8S) + t(400, 122, "pod canteen-…-w28mx", 11.5, 700, INK, "middle") + t(400, 140, "labels:  app = canteen", 10.5, 500, K8S, "middle")
    sel = [("Deployment", "selector.matchLabels"), ("Service", "spec.selector"), ("PodDisruptionBudget", "spec.selector"), ("topology spread", "labelSelector")]
    for i, (n, s) in enumerate(sel):
        y = i * 54
        b += box(0, y, 190, 44, "#efebe0", MUTED) + t(12, y + 19, n, 11.5, 700, INK) + t(12, y + 35, f"{s}: app = canteen", 9.6, 400, MUTED)
        b += line(192, y + 22, 298, 46 if i < 2 else 126, K8S, "arK")
    b += t(520, 50, "Selectors find pods by", 11, 400, MUTED) + t(520, 66, "label, never by name.", 11, 400, MUTED)
    b += t(520, 90, "Names change on every", 11, 400, MUTED) + t(520, 106, "restart. Labels stay.", 11, 400, MUTED)
    return svg(680, 214, b)


def request_path():
    b = ""
    b += box(0, 74, 120, 52, "#ece8dd", MUTED) + t(60, 96, "your terminal", 11.5, 700, INK, "middle") + t(60, 113, "curl localhost:30080", 8.8, 500, MUTED, "middle")
    b += box(170, 74, 150, 52, "#e1f3f0", KIND) + t(245, 96, "host port 30080", 11.5, 700, KIND, "middle") + t(245, 113, "published by Docker", 9.5, 400, INK, "middle")
    b += box(370, 56, 150, 88, "#e1f3f0", KIND) + t(445, 80, "control-plane", 11.5, 700, KIND, "middle") + t(445, 96, "container, port 30080", 9.5, 400, INK, "middle") + t(445, 116, "kube-proxy picks one", 9.5, 600, INK, "middle") + t(445, 130, "ready pod", 9.5, 600, INK, "middle")
    b += box(570, 8, 110, 52, "#e6edfb", K8S) + t(625, 30, "pod on worker2", 10.5, 700, INK, "middle") + t(625, 47, "10.244.2.2:8080", 9.5, 500, K8S, "middle")
    b += box(570, 140, 110, 52, "#e6edfb", K8S) + t(625, 162, "pod on worker3", 10.5, 700, INK, "middle") + t(625, 179, "10.244.1.2:8080", 9.5, 500, K8S, "middle")
    b += line(122, 100, 168, 100) + line(322, 100, 368, 100)
    b += line(522, 84, 568, 40, K8S, "arK") + line(522, 116, 568, 164, K8S, "arK")
    b += t(0, 220, "Only pods that pass their readiness probe are in the list kube-proxy chooses from.", 10, 400, MUTED)
    return svg(680, 232, b)


def rolling():
    b = ""
    rows = [
        ("1  start", [("old", "A"), ("old", "B")], "2 pods"),
        ("2  surge", [("old", "A"), ("old", "B"), ("new", "C")], "C is starting, A and B keep serving"),
        ("3  C ready", [("gone", "A"), ("old", "B"), ("new", "C"), ("new", "D")], "A stops, D starts"),
        ("4  D ready", [("gone", "A"), ("gone", "B"), ("new", "C"), ("new", "D")], "B stops"),
    ]
    for r, (name, pods, note) in enumerate(rows):
        y = r * 52
        b += t(0, y + 28, name, 11.5, 700, INK)
        for i, (k, n) in enumerate(pods):
            x = 100 + i * 52
            if k == "old":
                b += box(x, y + 8, 44, 30, "#ece8dd", MUTED, 6) + t(x + 22, y + 28, n, 12, 700, INK, "middle")
            elif k == "new":
                fill = "#fff" if (r == 1 and n == "C") or (r == 2 and n == "D") else "#e6edfb"
                dash = "4 3" if fill == "#fff" else ""
                b += box(x, y + 8, 44, 30, fill, K8S, 6, dash) + t(x + 22, y + 28, n, 12, 700, K8S, "middle")
            else:
                b += box(x, y + 8, 44, 30, "none", RULE, 6, "3 3") + t(x + 22, y + 28, n, 12, 500, "#a7a191", "middle")
        b += t(340, y + 28, note, 11, 400, MUTED)
    b += t(100, 222, "Grey: old pods. Blue: new pods. Dashed outline: started, not ready yet.", 10, 400, MUTED)
    b += t(100, 238, "Never fewer than 2 ready pods (maxUnavailable 0), never more than 3 pods at all (maxSurge 1).", 10, 400, MUTED)
    return svg(680, 248, b)


def timeline():
    b = ""
    b += f'<line x1="20" y1="100" x2="660" y2="100" stroke="{INK}" stroke-width="2"/>'
    ticks = [(20, "0 s", "docker stop on a worker.", "Its kubelet goes silent."), (330, "about 40 s", "node controller gives up:", "node NotReady, pod not Ready,", "removed from the Service."), (650, "about 5 min", "pods on the dead node", "are evicted and replaced.")]
    for x, lab, *lines in ticks:
        b += f'<line x1="{x}" y1="92" x2="{x}" y2="108" stroke="{INK}" stroke-width="2"/>'
        anchor = "start" if x < 100 else ("end" if x > 600 else "middle")
        b += t(x, 128, lab, 12, 700, INK, anchor)
        for i, l in enumerate(lines):
            b += t(x, 146 + i * 15, l, 10, 400, MUTED, anchor)
    b += f'<rect x="20" y="70" width="310" height="16" rx="3" fill="{DEMO}" opacity="0.85"/>'
    b += t(175, 82, "requests to the dead pod time out", 10.5, 600, "#fff", "middle")
    b += f'<rect x="330" y="70" width="320" height="16" rx="3" fill="{KIND}" opacity="0.85"/>'
    b += t(490, 82, "only the surviving pod answers", 10.5, 600, "#fff", "middle")
    b += t(20, 40, "Measured in this repo: 48 of 481 requests failed, in a window of about 60 s.", 11, 600, INK)
    b += t(20, 56, "The scale is not linear. The 40 s and 5 min figures are Kubernetes defaults.", 10, 400, MUTED)
    return svg(680, 200, b)
