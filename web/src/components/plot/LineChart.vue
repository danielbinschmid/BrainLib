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
import { IPlot, DataFrameEntry, getRows, DataFrameRow, RemainderConfig } from "../../data/Plot";
import * as form from "./form";
import * as api from "../../data/api";
import { getSimpleExampleDataFrame, getExampleDataFrame} from "../../data/ExampleDataFrames";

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

    private padding = 30;

    private dataFrame: api.DataFrame = getExampleDataFrame();
    //@Prop()
    //dataFrame!: api.DataFrame;

    private xAxisColumn ="c:dimension";
    //@Prop()
    //private xAxisColumn!: string;
    private yAxisColumn= "c:VSA";
    //@Prop()
    //private yAxisColumn!: string;

    private metric = "classification_acc";
    //@Prop()
    //private metric!: string

    private remainderConfig: DataFrameEntry[] = [
            {
                column: "c:encoding",
                value: "n-gram"
            }
        ]
    //@Prop()
    //private remainderConfig!: DataFrameEntry[]

    private allSeriesData: {
        name: string;
        data: { x: string; y: number }[];
    }[] = this.series


    private get series(): {
        name: string;
        data: { x: string; y: number }[];
    }[] {
        // map data frame to all series data

        // {keys: DataFrameEntry[], metrics: DataFrameEntry[]}[]
        let valuesToPlot: {keys: DataFrameRow, metrics: DataFrameRow}[] = getRows(this.dataFrame, [this.xAxisColumn, this.yAxisColumn], [this.metric], [{entries: this.remainderConfig}])
        let seriesData: {
        name: string;
        data: { x: string; y: number }[];
    }[] = []
        let dataArray: {x: string, y: number}[] = [];
        while (valuesToPlot.length >= 1) {
            let yAxisValue = String(valuesToPlot[0].keys.entries[this.yAxisColumn].value)
            for (let valueToPlot of valuesToPlot) {
                console.log(valueToPlot.keys.entries)
            }
            console.log("this is the yAxisValue: " + yAxisValue)
            dataArray= [];
            console.log("for the metric " + this.metric)
            console.log(valuesToPlot[0].metrics.entries[this.metric])
            console.log(valuesToPlot[0].keys.entries)
            if (typeof(valuesToPlot[0].metrics.entries[this.metric].value) != 'number') {
                console.log(valuesToPlot[0].metrics.entries[this.metric].value)
                console.log("unfortunately the metric to plot is not a number which is required for a heatmap")
                break;
            } else {
                dataArray.push({x: String(valuesToPlot[0].keys.entries[this.xAxisColumn].value), y: valuesToPlot[0].metrics.entries[this.metric].value}) 
                valuesToPlot.splice(0, 1);
                // iterate through rows
                var i = 0
                
                let indecesToBeRemoved: number[] = []
                for (let row of valuesToPlot) {
                    console.log("//")
                    console.log(String(row.keys.entries[this.yAxisColumn].value))
                    console.log(String(row.keys.entries[this.xAxisColumn].value))
                    console.log("//")
                    if (String(row.keys.entries[this.yAxisColumn].value) == yAxisValue) {
                        console.log("this is the xAxisValue: " + String(row.keys.entries[this.xAxisColumn].value))
                        dataArray.push({x: String(row.keys.entries[this.xAxisColumn].value), y: row.metrics.entries[this.metric].value})
                        indecesToBeRemoved.push(i)
                    }
                    i++;
                }
                var numberOfRemoved = 0;
                for (let index of indecesToBeRemoved) {
                    valuesToPlot.splice(index - numberOfRemoved, 1);
                    numberOfRemoved ++;
                }
            }
            seriesData.push({name: yAxisValue, data: dataArray})
        }
        return seriesData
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
