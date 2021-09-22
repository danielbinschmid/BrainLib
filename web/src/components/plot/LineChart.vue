<template>
    <div>
        <canvas ref="linechart" />
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import { ChartOptions } from "chart.js";
import Chart from "chart.js/auto";
import { Watch } from "vue-property-decorator";

/**
 * Line chart example using chart.js
 */
@Component({
    name: "LineChart",
})
export default class LineChart extends Vue {
    private chart?: Chart;

    /**
     * Getter for some example chart data
     */
    private get chartData() {
        return {
            labels: [0, 1, 2, 5, 7, 9],
            datasets: [
                {
                    label: "Line 1",
                    fill: false,
                    borderColor:
                        this.$vuetify.theme.currentTheme.accent?.toString(),
                    data: [
                        { x: 0, y: 0 },
                        { x: 1, y: 4 },
                        { x: 2, y: 2 },
                        { x: 5, y: -1 },
                        { x: 9, y: 10 },
                    ],
                },
                {
                    label: "Line 2",
                    fill: false,
                    borderColor:
                        this.$vuetify.theme.currentTheme.accent?.toString(),
                    data: [
                        { x: 0, y: -2 },
                        { x: 9, y: 4 },
                    ],
                },
            ],
        };
    }

    /**
     * Getter for the chartoptions
     */
    private get chartOptions(): ChartOptions {
        return {
            responsive: true,
            scales: {
                x: {
                    grid: {
                        color: this.$vuetify.theme.currentTheme.secondary?.toString(),
                    },
                },
                y: {
                    grid: {
                        color: this.$vuetify.theme.currentTheme.secondary?.toString(),
                    },
                },
            },
        };
    }

    /**
     * Called after mount, renders the chart
     */
    mounted(): void {
        this.rerender();
    }

    @Watch("$vuetify.theme.dark")
    rerender(): void {
        const linechart = this.$refs.linechart;
        if (this.chart != undefined) {
            this.chart.destroy();
        }
        this.chart = new Chart(linechart as HTMLCanvasElement, {
            type: "line",
            options: this.chartOptions,
            data: this.chartData,
        });
    }
}
</script>
