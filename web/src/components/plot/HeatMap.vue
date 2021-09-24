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
import { Plot, DataFrameEntry, getRows, DataFrameRow } from "../../data/Plot";
import * as form from "./form";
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
     * Data about the plot, which should be rendered.
     */
    @Prop()
    plot!: Plot;

    /**
     * Data frame which contains the needed data for rendering the plot.
     */
    @Prop()
    dataFrame!: api.DataFrame;

    private xAxisColumn = "l:gold_truth_lang";
    //@Prop()
    //private xAxisColumn!: string;
    private yAxisColumn = "l:estimated_lang";
    //@Prop()
    //private yAxisColumn!: string;

    private metric = "classification_hits";
    //@Prop()
    //private metric!: string

    /**
     * Data frame which contains the needed data for rendering the plot.
     */
    private remainderConfig: DataFrameEntry[] = [
        {
            column: "c:VSA",
            value: "BSC",
        },
        {
            column: "c:dimension",
            value: 5000,
        },
        {
            column: "c:encoding",
            value: "n-gram",
        },
    ];
    //@Prop()
    //private remainderConfig!: DataFrameEntry[]

    /**
     * Saves all series data in this variable.
     */
    private allSeriesData: {
        name: string;
        data: { x: string; y: number }[];
    }[] = this.series;

    /**
     * Getter for the series of data.
     *
     * @returns a series of data
     */
    private get series(): {
        name: string;
        data: { x: string; y: number }[];
    }[] {
        // map data frame to all series data

        // {keys: DataFrameEntry[], metrics: DataFrameEntry[]}[]
        let valuesToPlot: { keys: DataFrameRow; metrics: DataFrameRow }[] =
            getRows(
                this.dataFrame,
                [this.xAxisColumn, this.yAxisColumn],
                [this.metric],
                this.remainderConfig
            );

            console.log(valuesToPlot.length);

        let seriesData: {
            name: string;
            data: { x: string; y: number }[];
        }[] = [];

        let dataArray: { x: string; y: number }[] = [];

        while (valuesToPlot.length >= 1) {
            let yAxisValue = String(
                valuesToPlot[0].keys.entries[this.yAxisColumn].value
            );
            
            dataArray = [];
            
            if (
                typeof valuesToPlot[0].metrics.entries[this.metric].value !=
                "number"
            ) {
                break;
            } else {

                dataArray.push({
                    x: String(
                        valuesToPlot[0].keys.entries[this.xAxisColumn].value
                    ),
                    y: valuesToPlot[0].metrics.entries[this.metric].value,
                });

                valuesToPlot.splice(0, 1);

                // iterate through rows
                var i = 0;
                let indecesToBeRemoved: number[] = [];
                for (let row of valuesToPlot) {
            
                    if (
                        String(row.keys.entries[this.yAxisColumn].value) ==
                        yAxisValue
                    ) {
                        dataArray.push({
                            x: String(row.keys.entries[this.xAxisColumn].value),
                            y: row.metrics.entries[this.metric].value,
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
                    this.$vuetify.theme.currentTheme.secondary?.toString(),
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