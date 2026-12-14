import gradio as gr

EXPLAINER_URL = (
    "https://neurips-2026-mlintern-repro-reimagenet-2608-1378-9cdcef0.static.hf.space"
)

CSS = """
html, body {
  margin: 0;
  padding: 0;
  background: #FAF6EE;
}
.gradio-container {
  max-width: none !important;
  width: 100% !important;
  padding: 0 !important;
  margin: 0 !important;
  background: #FAF6EE !important;
}
.embed-shell {
  width: 100%;
  min-height: 100vh;
  background: #FAF6EE;
}
.embed-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 10px 16px;
  border-bottom: 1.5px solid #1E1A17;
  background: #EFE6D8;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #1E1A17;
}
.embed-bar a {
  color: #8B1A3A;
  text-decoration: none;
  border-bottom: 1px solid currentColor;
}
.embed-frame {
  display: block;
  width: 100%;
  height: calc(100vh - 41px);
  min-height: 900px;
  border: 0;
  background: #FAF6EE;
}
@media (max-width: 768px) {
  .embed-frame {
    height: 1400px;
    min-height: 1400px;
  }
  .embed-bar {
    align-items: flex-start;
    flex-direction: column;
  }
}
"""

with gr.Blocks(
    title="What Do You See? — ReImageNet (arXiv:2608.13783)",
    css=CSS,
    fill_width=True,
) as demo:
    gr.HTML(
        f"""
<div class="embed-shell">
  <div class="embed-bar">
    <span>Interactive explainer · ReImageNet</span>
    <a href="{EXPLAINER_URL}" target="_blank" rel="noopener noreferrer">Open full screen ↗</a>
  </div>
  <iframe
    class="embed-frame"
    src="{EXPLAINER_URL}"
    title="What Do You See? — ReImageNet interactive explainer"
    loading="eager"
    allow="clipboard-write"
  ></iframe>
</div>
"""
    )

demo.launch()
