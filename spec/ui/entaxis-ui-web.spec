/// Static web profile. Strings enter only escaped text and attribute positions.
package entaxis-ui-web;
use entaxis-ui, html;

/// Keep the tutorial's existing typography and inspection hooks.
fn eui_card_class(role: String) -> String {
    {label: "card-no", title: "card-title", body: "card-lead", secondary: "card-meta"}[role]
}

/// A positioned pseudo-element extends the title link's hit area over the card. Its siblings are
/// available to a reader without competing with its accessible name.
fn eui_chapter_style() -> String {
    let layout = eui_node(eui_chapter_definition(), "body").layout;
    let space = {"space.sm": ".55rem", "space.lg": "1.35rem 1.35rem 1.2rem"};
    ".eui-card{display:flex;flex-direction:column;position:relative;box-sizing:border-box;min-i\
        nline-size:0;inline-size:100%;height:100%;gap:"
        + space[layout.gap]
        + ";padding:"
        + space[layout.padding]
        + ";overflow-wrap:anywhere;border:1px solid \
            var(--border);border-radius:var(--radius);background:var(--surface);color:var(--ink\
            )}"
        + ".eui-card>.card{display:flex;justify-content:center;position:static;min-height:44px;\
            height:auto;margin-block:-.35rem;padding:0;overflow:visible;border:0;background:tra\
            nsparent;color:inherit;box-shadow:none;transform:none;transition:none}"
        + ".eui-card>.card::after{content:'';position:absolute;inset:0;width:auto;background:tr\
            ansparent;transform:none;transition:none}"
        + ".eui-card>.card:focus-visible{outline:2px solid \
            var(--accent-text);outline-offset:2px;border-radius:var(--radius)}"
        + ".eui-card:hover{border-color:var(--accent);box-shadow:0 20px 40px -30px rgb(0 0 0 / \
            .5)}"
        + "@media(prefers-reduced-motion:no-preference){.eui-card{transition:border-color \
            .2s,transform .2s,box-shadow .2s}.eui-card:hover{transform:translateY(-2px)}}"
}

/// The list owns its li. Only the title is inside the anchor so its visible and accessible names
/// agree.
component PortableChapter(tree: entaxis-ui::ChapterView) {
    <If test={eui_valid_chapter(tree)}>
      <div class="eui-card" data-eui="chapter">
        <Each of={tree.content} as="r">
          <If test={r.role == "title"}>
            <a class="card" href={tree.href} aria-label={tree.name}>
              <span class="card-title">{r.text}</span>
            </a>
            <Else>
              <span class={eui_card_class(r.role)}>{r.text}</span>
            </Else>
          </If>
        </Each>
      </div>
    </If>
}
