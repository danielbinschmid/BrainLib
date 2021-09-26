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
import { IPlot, DataFrameEntry, getRows, DataFrameRow, RemainderConfig } from "../data/Plot";
import * as api from "../data/api";


@Component({
    name: "Heatmap",
})
export default class Heatmap extends Vue {

    @Prop()
    private plot!: IPlot;

    /**
     * Extracts the relevant data from the plot property. 
     */
    private get series(): {
        name: string;
        data: { x: string; y: number }[];
    }[] {
        const xAxisColumn: string = this.plot.data.get("x-Axis Metric") as string;
        const yAxisColumn: string = this.plot.data.get("y-Axis Metric") as string;
        const metric: string = this.plot.data.get("Metric to Compare") as string;
        const dataFrame: api.DataFrame = this.plot.dataFrame;
        const duplicateResolver = this.plot.data.get("Duplicate value result");
        let remainderConfig: RemainderConfig[] = [];
        if (typeof(duplicateResolver) == "object" && !Array.isArray(duplicateResolver)) {
            remainderConfig = duplicateResolver.result;
        }
        return this.getSeriesFromRemainderConfig(dataFrame, xAxisColumn, yAxisColumn, metric, remainderConfig);
    }


    /**
     * Extracts the relevant data from a data frame using a RemainderConfig which is tailored to the x-axis, y-axis and metric column.
     * @param dataFrame the data frame to plot.
     * @param xAxisColumn the x-axis of the plot.
     * @param yAxisColumn the y-axis of the plot.
     * @param metric the metric of the plot.
     * @param remainderConfig the RemainderConfig of the plot.
     */
    private getSeriesFromRemainderConfig(dataFrame: api.DataFrame, xAxisColumn: string, yAxisColumn: string, metric: string, remainderConfig: RemainderConfig[]): {
        name: string;
        data: { x: string; y: number }[];
    }[] {
        let valuesToPlot: {keys: DataFrameRow, metrics: DataFrameRow}[] = getRows(dataFrame, [xAxisColumn, yAxisColumn], [metric], remainderConfig)
        let seriesData: {
        name: string;
        data: { x: string; y: number }[];
    }[] = []
        let dataArray: {x: string, y: number}[] = [];
        while (valuesToPlot.length >= 1) {
            let yAxisValue = String(valuesToPlot[0].keys.entries[yAxisColumn].value)
            dataArray= [];
            if (typeof(valuesToPlot[0].metrics.entries[metric].value) != 'number') {
                console.log("unfortunately the metric to plot is not a number which is required for a heatmap")
                break;
            } else {
                dataArray.push({x: String(valuesToPlot[0].keys.entries[xAxisColumn].value), y: valuesToPlot[0].metrics.entries[metric].value}) 
                valuesToPlot.splice(0, 1);
                var i = 0;                
                let indecesToBeRemoved: number[] = []
                for (let row of valuesToPlot) {
                    if (String(row.keys.entries[yAxisColumn].value) == yAxisValue) {
                        dataArray.push({x: String(row.keys.entries[xAxisColumn].value), y: row.metrics.entries[metric].value});
                        indecesToBeRemoved.push(i);
                    }
                    i++;
                }
                var numberOfRemoved = 0;
                for (let index of indecesToBeRemoved) {
                    valuesToPlot.splice(index - numberOfRemoved, 1);
                    numberOfRemoved ++;
                }
            }
            seriesData.push({name: yAxisValue, data: dataArray});
        }
        return seriesData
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