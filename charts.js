// Draws a chart file in its own colours, without a background box.
// Data files named inside a chart are looked up in the same folder as the chart file,
// so a chart in project_data/ finds its CSV in project_data/ too.
//
// On narrow screens (phones), project charts get two adjustments, because a chart cannot reflow like text:
//   1. the chart's title and subtitle become normal text above it, so they wrap instead of squeezing the chart;
//   2. the chart keeps a minimum width and can be scrolled sideways, with a short hint underneath.
const NARROW = 700;        // below this container width (in pixels), use the phone layout
const MIN_WIDTH = 540;     // the narrowest a project chart is drawn on a phone

async function draw(place, file) {
    const chart = await (await fetch(file)).json();
    chart.background = "transparent";
    const folder = file.includes("/") ? file.slice(0, file.lastIndexOf("/") + 1) : "";
    const box = document.querySelector(place);

    if (file.includes("project_data/") && box && box.clientWidth < NARROW) {
        const t = chart.title;
        if (t) {
            const head = document.createElement("div");
            head.className = "chart-head";
            const title = document.createElement("p");
            title.className = "chart-title";
            title.textContent = typeof t === "string" ? t : t.text;
            head.appendChild(title);
            const subs = typeof t === "object" && t.subtitle ? [].concat(t.subtitle) : [];
            for (const line of subs) {
                const p = document.createElement("p");
                p.className = "chart-sub";
                p.textContent = line;
                head.appendChild(p);
            }
            box.parentNode.insertBefore(head, box);
            delete chart.title;
        }
        const width = Math.max(box.clientWidth, MIN_WIDTH);
        chart.width = width;
        chart.autosize = { type: "fit-x", contains: "padding" };
        box.classList.add("chart-scroll");
        if (width > box.clientWidth) {
            const hint = document.createElement("p");
            hint.className = "chart-hint";
            hint.textContent = "Swipe sideways to see the whole chart →";
            box.parentNode.insertBefore(hint, box.nextSibling);
        }
    }
    return vegaEmbed(place, chart, { loader: { baseURL: folder } });
}
