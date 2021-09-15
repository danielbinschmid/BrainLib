<template>
    <div>
        <div ref="linechart">
            <apexchart
                type="line"
                :options="chartOptions"
                :series="series"
            ></apexchart>
        </div>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import { IPlot } from "../../data/Plot";
import * as form from "./form";
import * as api from "../../data/api";

/**
 * Line chart example using apex chart
 */
@Component({
    name: "line-chart",
})
export default class LineChart extends Vue {
    /**
     * Data about the plot, which should be rendered.
     */

    /**
     * Data frame which contains the needed data for rendering the plot.
     */
    @Prop()
    dataFrame!: api.DataFrame;

    private padding = 30;

    /**
     * Series data to be shown in the plot.
     */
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
            x: "a", y: 6
        }, {
            x: "b", y: 9
        }]
    }
    ]

    /**
     * Getter for the series
     */
    private get series() {
        return this.allSeriesData;
    }

    /**
     * Getter for the chartoptions
     */
    private get chartOptions() {
        return {
            chart: {
                type: "line",
                zoom: {
                    type: "x",
                    enabled: true,
                    autoScaleYaxis: true,
                },
            },
            dataLabels: {
                enabled: true,
            },
            stroke: {
                curve: "smooth",
            },
            title: {
                text: "plot title",
                align: "left",
                offsetY: this.padding,
                offsetX: this.padding + 30,
            },
            grid: {
                row: {
                    colors: ["#f3f3f3", "transparent"], // takes an array which will be repeated on columns
                    opacity: 0.5,
                },
                padding: {
                    top: this.padding,
                    right: this.padding,
                    bottom: this.padding,
                    left: this.padding,
                },
            },
            xaxis: {
                type: "category",
                categories: ["x1", "x2", "x3"],
                showAlways: true,
                title: {
                    text: "x",
                },
            },
            yaxis: {
                floating: false,
                decimalsInFloat: 3,
                title: {
                    text: "y",
                },
                labels: {
                    align: "right",
                },
            },
            legend: {
                show: true,
                showForSingleSeries: true,
                position: "top",
                horizontalAlign: "right",
                floating: true,
                offsetY: 0,
                offsetX: -20,
            },
        };
    }
}
</script>
