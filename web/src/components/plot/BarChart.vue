<template>
    <div>
        <apexchart
            type="bar"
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
    name: "BarChart",
})
export default class BarChart extends Vue {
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
        data: (number | null)[];
    }[] = [
        {
            name: "a",
            data: [3,5,2,1,null,43,2,3]
        }, 
        {
            name: "b",
            data: [3,7,4,9,0,63,3,1]
        }
    ];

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
                type: "bar",
                zoom: {
                    enabled: true,
                    type: "xy",
                },
            },
            plotOptions: {
                bar: {
                    horizontal: false,
                    columnWidth: "55%",
                    endingShape: "rounded",
                },
            },
            dataLabels: {
                enabled: false,
            },
            stroke: {
                show: true,
                width: 2,
                colors: ["transparent"],
            },
            xaxis: {
                categories: ["1", "2", "3", "4"],
            },
        };
    }

}
</script>