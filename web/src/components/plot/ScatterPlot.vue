<template>
    <div>
        <apexchart
            type="scatter"
            :options="chartOptions"
            :series="series"
        ></apexchart>
    </div>
</template>
<script lang="ts">
import Vue from "vue";
import { Component, Prop } from "vue-property-decorator";
import { DataFrame } from "@/data/api";
import { IPlot } from "@/data/Plot";

@Component({
    name: "ScatterPlot",
})
export default class ScatterPlot extends Vue {
    /**
     * Data about the plot, which should be rendered.
     */
    @Prop()
    plot!: IPlot;

    /**
     * Data frame which contains the needed data for rendering the plot.
     */
    @Prop()
    dataFrame!: DataFrame;

    private allSeriesData: {
        name: string;
        data: [x: number, y: number][];
    }[] = [
        {
            name: "a",
            data: [[2,4], [3,5], [1,5]],
        }, 
        {
            name: "b",
            data: [[4,6], [3,6], [1,7]],
        }
    ]

    /**
     * Getter for the series.
     *
     * @returns the series
     */
    private get series() {
        return this.allSeriesData;
    }

    private get chartOptions() {
        return {
            chart: {
                type: "scatter",
                zoom: {
                    enabled: true,
                    type: "xy",
                },
            },
            xaxis: {
                tickAmount: 10,
                labels: {
                    formatter: function (val: any) {
                        return parseFloat(val).toFixed(1);
                    },
                },
            },
            yaxis: {
                tickAmount: 7,
            },
        };
    }
}
</script>