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
import { IPlot, DataFrameEntry, getRows, DataFrameRow } from "../data/Plot";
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

        // {keys: DataFrameEntry[], metrics: DataFrameEntry[]}[]
        let valuesToPlot: {keys: DataFrameRow, metrics: DataFrameRow}[] = getRows(this.dataFrame, [this.xAxisColumn, this.yAxisColumn], [this.metric], this.remainderConfig)
        this.allSeriesData = []
        let dataArray: {x: string, y: number}[] = [];
        while (valuesToPlot.length > 1) {
            let yAxisValue = String(valuesToPlot[0].keys.entries[this.yAxisColumn])
            dataArray= [];
            if (typeof(valuesToPlot[0].metrics.entries[this.metric]) != 'number') {
                console.log("unfortunately the metric to plot is not a number which is required for a heatmap")
            } else {
                dataArray.push({x: String(valuesToPlot[0].keys.entries[this.xAxisColumn]), y: valuesToPlot[0].metrics.entries[this.metric].value}) 
                valuesToPlot = valuesToPlot.filter(obj => obj !== valuesToPlot[0]);

                // iterate through rows
                let filteredValuesToPlot = valuesToPlot;
                for (let row of valuesToPlot) {
                    if (String(row.keys.entries[this.yAxisColumn].value) == yAxisValue) {
                        dataArray.push({x: String(row.keys.entries[this.xAxisColumn]), y: row.metrics.entries[this.metric].value})
                        filteredValuesToPlot = valuesToPlot.filter(obj => obj !== row);
                    }
                }
                valuesToPlot = filteredValuesToPlot;

            }
            this.allSeriesData.push({name: yAxisValue, data: dataArray})
        }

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