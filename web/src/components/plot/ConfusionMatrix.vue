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
import { IPlot } from "../../data/Plot";
import * as form from "./form";
import * as api from "../../data/api";
import { getSimpleExampleDataFrame } from "../../data/ExampleDataFrames";
import { PlotType } from "@/data/PlotType";

@Component({
    name: "ConfusionMatrix",
})
export default class ConfusionMatrix extends Vue {
    /**
     * Data about the plot, which should be rendered.
     */
    @Prop()
    plot!: IPlot;
    /**
     * Data frame which contains the needed data for rendering the plot.
     */
    //@Prop()
    //dataFrame!: api.DataFrame;
    private dataFrame = getSimpleExampleDataFrame();

    private allSeriesData: {
        name: string;
        data: { x: string; y: number }[];
    }[] = [{
        name: "a",
        data: [ {
            x: "a", y: 3
        }, {
            x: "b", y: 4
        }]
    }, 
    {
        name: "b",
        data: [ {
            x: "a", y: 3
        }, {
            x: "b", y: 4
        }]
    }
    ]

    /**
     * Getter for the series of data.
     *
     * @returns a series of data
     */
    private get series() {
        return this.allSeriesData;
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