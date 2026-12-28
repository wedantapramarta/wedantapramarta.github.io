// Draws a chart file in its own colours, without a background box.
// Data files named inside a chart are looked up in the same folder as the chart file,
// so a chart in project_data/ finds its CSV in project_data/ too.
async function draw(place, file) {
    const chart = await (await fetch(file)).json();
    chart.background = "transparent";
    const folder = file.includes("/") ? file.slice(0, file.lastIndexOf("/") + 1) : "";
    return vegaEmbed(place, chart, { loader: { baseURL: folder } });
}
