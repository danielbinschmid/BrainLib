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
import VueApexCharts from "vue-apexcharts";
import * as api from "../data/api";

@Component({
    name: "ConfusionMatrix",
})
export default class ConfusionMatrix extends Vue {
    /**
     * 
     */
    @Prop()
    formData!: Map<
        string,
        string | number | boolean | string[] | number[] | boolean[]
    >;

    /**
     * 
     * 
     */
    @Prop()
    dataFrame!: api.DataFrame;

    /**
     * Getter for the plot data.
     */
    private get series() {
        return [
            {
                name: "row_1",
                data: [
                    { x: "w1", y: 0 },
                    { x: "w2", y: 47 },
                    { x: "w3", y: 66 },
                    { x: "w4", y: 23 },
                    { x: "w5", y: 34 },
                    { x: "w6", y: 17 },
                ],
            },
            {
                name: "row_2",
                data: [
                    { x: "w1", y: 48 },
                    { x: "w2", y: 76 },
                    { x: "w3", y: 67 },
                    { x: "w4", y: 10 },
                    { x: "w5", y: 90 },
                    { x: "w6", y: 0 },
                ],
            },
            {
                name: "row_3",
                data: [
                    { x: "w1", y: 5 },
                    { x: "w2", y: 30 },
                    { x: "w3", y: 44 },
                    { x: "w4", y: 15 },
                    { x: "w5", y: 3 },
                    { x: "w6", y: 89 },
                ],
            },
        ];
    }

    /**
     * Getter for the plot options.
     */
    private get chartOptions() {
        return {
            chart: {
                type: "heatmap",
            },
            stroke: {
                width: 0,
            },
            plotOptions: {
                heatmap: {
                    radius: 30,
                    enableShades: false,
                    colorScale: {
                        ranges: [
                            {
                                from: 0,
                                to: 50,
                                color: "#008FFB",
                            },
                            {
                                from: 51,
                                to: 100,
                                color: "#00E396",
                            },
                        ],
                    },
                },
            },
            dataLabels: {
                enabled: true,
                style: {
                    colors: ["#fff"],
                },
            },
            xaxis: {
                type: "category",
            },
        };
    }
}
</script>