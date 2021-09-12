<template>
    <div>
        <apexchart
            type="heatmap"
            :options="chartOptions"
            :series="series"
        ></apexchart>
    </div>
</template>
<script lang="ts">
import Vue from "vue";
import { Component, Prop } from "vue-property-decorator";
import { IPlot, DataFrameEntry, getRows } from "../data/Plot";
import * as form from "../components/form";
import * as api from "../data/api";

@Component({
    name: "Heatmap",
})
export default class Heatmap extends Vue {
    /**
     * Data about the plot, which should be rendered.
     */
    @Prop()
    plot!: IPlot;

    /**
     * Data frame which contains the needed data for rendering the plot.
     */
    @Prop()
    dataFrame!: api.DataFrame;

    @Prop()
    private xAxisColumn!: string;

    @Prop()
    private yAxisColumn!: string;

    @Prop()
    private metric!: string

    @Prop()
    private remainderConfig!: DataFrameEntry[]

    private allSeriesData!: {
        name: string;
        data: { x: string; y: number }[];
    }[]


    private mounted(): void {
        // map data frame to all series data

        getRows(this.dataFrame, [this.xAxisColumn, this.yAxisColumn], [this.metric], this.remainderConfig)
    }


    /**
     * Getter for the chart options.
     *
     * @returns the chart options
     */
    private get chartOptions() {
        return {
            chart: {
                type: "heatmap",
            },
            stroke: {
                width: 1,
                colors: [
                    "this.$vuetify.theme.currentTheme.secondary?.toString()",
                ],
            },
            colors: [this.$vuetify.theme.currentTheme.accent?.toString()],
            dataLabels: {
                enabled: true,
                style: {
                    colors: [
                        this.$vuetify.theme.currentTheme.secondary?.toString(),
                    ],
                },
            },
            xaxis: {
                type: "category",
            },
        };
    }    
}
</script>