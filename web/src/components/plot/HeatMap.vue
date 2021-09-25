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
import {
    Plot,
    DataFrameEntry,
    getRows,
    DataFrameRow,
    RemainderConfig,
} from "../../data/Plot";
import * as form from "../../components/plot/form";
import * as api from "../../data/api";
import {
    getSimpleExampleDataFrame,
    getExampleDataFrame,
} from "../../data/ExampleDataFrames";

@Component({
    name: "HeatMap",
})
export default class HeatMap extends Vue {
    /**
     * Data frame which contains the needed data for rendering the plot.
     */

    @Prop()
    private plot!: Plot;

    /**
     * Data frame containing the data for plot rendering.
     */
    @Prop()
    dataFrame!: api.DataFrame;

    private allSeriesData: {
        name: string;
        data: { x: string; y: number }[];
    }[] = this.series;

    private get series(): {
        name: string;
        data: { x: string; y: number }[];
    }[] {
        const xAxisColumn: string = this.plot.data["x-Axis Metric"] as string;
        const yAxisColumn: string = this.plot.data["y-Axis Metric"] as string;
        const metric: string = this.plot.data["Metric to Compare"] as string;
        const dataFrame: api.DataFrame = this.dataFrame;
        const duplicateResolver = this.plot.data["Duplicate value result"];
        let remainderConfig: DataFrameEntry[] = [];
        if (
            typeof duplicateResolver == "object" &&
            !Array.isArray(duplicateResolver)
        ) {
            // convert duplicate resolver into DataFrameEntry[] // get column by .label and value by .model
            remainderConfig = duplicateResolver.result;
        } else {
            console.log("empty remainder config");
        }
        return this.getSeriesFromRemainderConfig(
            dataFrame,
            xAxisColumn,
            yAxisColumn,
            metric,
            remainderConfig
        );
        // map data frame to all series data

        // {keys: DataFrameEntry[], metrics: DataFrameEntry[]}[]
    }

    private getSeriesFromRemainderConfig(
        dataFrame: api.DataFrame,
        xAxisColumn: string,
        yAxisColumn: string,
        metric: string,
        remainderConfig: DataFrameEntry[]
    ): {
        name: string;
        data: { x: string; y: number }[];
    }[] {
        let valuesToPlot: {
            keys: DataFrameRow;
            metrics: DataFrameRow;
        }[] = getRows(
            dataFrame,
            [xAxisColumn, yAxisColumn],
            [metric],
            [{ entries: remainderConfig }]
        );
        console.log("VALUES TO PLOT");
        console.log(valuesToPlot);
        let seriesData: {
            name: string;
            data: { x: string; y: number }[];
        }[] = [];
        let dataArray: { x: string; y: number }[] = [];
        while (valuesToPlot.length >= 1) {
            let yAxisValue = String(
                valuesToPlot[0].keys.entries[yAxisColumn].value
            );
            for (let valueToPlot of valuesToPlot) {
                console.log(valueToPlot.keys.entries);
            }
            console.log("this is the yAxisValue: " + yAxisValue);
            dataArray = [];
            console.log(metric);
            console.log(valuesToPlot[0].keys.entries);
            if (
                typeof valuesToPlot[0].metrics.entries[metric].value != "number"
            ) {
                console.log(valuesToPlot[0].metrics.entries[metric].value);
                console.log(
                    "unfortunately the metric to plot is not a number which is required for a heatmap"
                );
                break;
            } else {
                dataArray.push({
                    x: String(valuesToPlot[0].keys.entries[xAxisColumn].value),
                    y: valuesToPlot[0].metrics.entries[metric].value,
                });
                valuesToPlot.splice(0, 1);
                // iterate through rows
                var i = 0;

                let indecesToBeRemoved: number[] = [];
                for (let row of valuesToPlot) {
                    console.log("//");
                    console.log(String(row.keys.entries[yAxisColumn].value));
                    console.log(String(row.keys.entries[xAxisColumn].value));
                    console.log("//");
                    if (
                        String(row.keys.entries[yAxisColumn].value) ==
                        yAxisValue
                    ) {
                        console.log(
                            "this is the xAxisValue: " +
                                String(row.keys.entries[xAxisColumn].value)
                        );
                        dataArray.push({
                            x: String(row.keys.entries[xAxisColumn].value),
                            y: row.metrics.entries[metric].value,
                        });
                        indecesToBeRemoved.push(i);
                    }
                    i++;
                }
                var numberOfRemoved = 0;
                for (let index of indecesToBeRemoved) {
                    valuesToPlot.splice(index - numberOfRemoved, 1);
                    numberOfRemoved++;
                }
            }
            seriesData.push({ name: yAxisValue, data: dataArray });
        }
        return seriesData;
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
