// Draws a chart file in its own colours, without a background box
async function draw(place, file) {
    const chart = await (await fetch(file)).json();
    chart.background = "transparent";
    return vegaEmbed(place, chart);
}
