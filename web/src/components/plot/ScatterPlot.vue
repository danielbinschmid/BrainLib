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
import { Plot, DataFrameRow, DataFrameEntry, getRows } from "@/data/Plot";

@Component({
    name: "ScatterPlot",
})
export default class ScatterPlot extends Vue {
    /**
     * Data about the plot, which should be rendered.
     */
    @Prop()
    plot!: Plot;

    /**
     * Data frame which contains the needed data for rendering the plot.
     */
    @Prop()
    dataFrame!: DataFrame;

    /**
     * The padding for the plot.
     */
    private padding = 30;

    /**
     * Saves all series data in this variable.
     */
    private allSeriesData: {
        name: string;
        data: [x: number, y: number][];
    }[] = this.getAllSeries();

    /**
     * Getter for the series.
     *
     * @returns the series
     */
    private get series() {
        return this.allSeriesData;
    }

    /**
     * Getter for the chart options.
     *
     * @returns the chart options.
     */
    private get chartOptions() {
        return {
            chart: {
                type: "scatter",
                zoom: {
                    enabled: true,
                    type: "xy",
                },
            },
            title: {
                text: this.plot.data["Name of Plot"],
                align: "center",
                offsetY: this.padding,
            },
            grid: {
                row: {
                    colors: ["#f3f3f3", "transparent"], // takes an array which will be repeated on columns
                    opacity: 0.5,
                },
                padding: {
                    top: this.padding,
                    right: this.padding,
                    left: this.padding,
                },
            },
            xaxis: {
                tickAmount: 10,
                labels: {
                    formatter: function (val: any) {
                        return parseFloat(val).toFixed(1);
                    },
                },
                title: {
                    text: this.getXAxisInput(),
                },
            },
            yaxis: {
                tickAmount: 7,
                title: {
                    text: this.getYAxisInput(),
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

    /**
     * Get the selected x-axis input.
     *
     * @returns the value of the selected x-axis input or "undefined" if x-axis input is undefined
     */
    private getXAxisInput(): string {
        let xAxisInput = this.plot.data["x-Axis Metric"];
        if (xAxisInput != undefined) {
            return xAxisInput.toString();
        } else {
            return "undefined";
        }
    }

    /**
     * Get the selected y-axis input.
     *
     * @returns the value of the selected y-axis input or "undefined" if y-axis input is undefined
     */
    private getYAxisInput(): string {
        let yAxisInput = this.plot.data["y-Axis Metric"];
        if (yAxisInput != undefined) {
            return yAxisInput.toString();
        } else {
            return "undefined";
        }
    }

    /**
     * Get the selected Metric to Compare input.
     *
     * @returns the value of the selected Metric to Compare input or "undefined" if Metric to Compare input is undefined
     */
    private getMetricToCompareInput(): string {
        let metricToCompareInput = this.plot.data["Metric to Compare"];
        if (metricToCompareInput != undefined) {
            return metricToCompareInput.toString();
        } else {
            return "undefined";
        }
    }

    /**
     * Get the input, which depends on Metric to Compare input.
     *
     * @returns the array of the input which depends on Metric to Compare input
     */
    private getMetricToCompareDependingInput(): (string | number | boolean)[] {
        let dependingInput = this.plot.data[this.getMetricToCompareInput()];
        if (dependingInput != undefined) {
            return dependingInput;
        } else {
            return [];
        }
    }

    /**
     * Get the data of the remainder config inputs.
     */
    private getRemainderConfigInput(): DataFrameEntry[] {
        let remainderInput = this.plot.data["Duplicate value result"];
        if (remainderInput != undefined) {
            return remainderInput.result;
        } else {
            return [];
        }
    }

    /**
     * Get all series data.
     *
     * @returns a list of all seires
     */
    private getAllSeries(): {
        name: string;
        data: [x: number, y: number][];
    }[] {
        const allSeries: { name: string; data: [x: number, y: number][] }[] =
            [];
        for (let value of this.getMetricToCompareDependingInput()) {
            allSeries.push(
                this.addSeries(value.toString(), this.getSeriesData(value))
            );
        }

        return allSeries;
    }

    /**
     * Generate a new series item.
     *
     * @param name of the series
     * @param data of the series
     * @returns a series
     */
    private addSeries(
        name: string,
        data: [x: number, y: number][]
    ): { name: string; data: [x: number, y: number][] } {
        return {
            name: name,
            data: data,
        };
    }

    /**
     * Get the data for a series by the selected metric to compare values.
     *
     * @param value of the metric to compare
     * @returns the data of a series
     */
    private getSeriesData(
        value: string | number | boolean | string[] | number[] | boolean[]
    ): [x: number, y: number][] {
        let seriesData: [x: number, y: number][] = [];
        const filteredRows: { keys: DataFrameRow; metrics: DataFrameRow }[] =
            getRows(
                this.dataFrame,
                [this.getXAxisInput(), this.getYAxisInput()],
                [this.getMetricToCompareInput()],
                [{ entries: this.getRemainderConfigInput() }]
            );

        for (const rows of filteredRows) {
            if (
                rows.metrics.entries[this.getMetricToCompareInput()].value ==
                value
            ) {
                seriesData.push([
                    rows.keys.entries[this.getXAxisInput()].value,
                    rows.keys.entries[this.getYAxisInput()].value,
                ]);
            }
        }
        return seriesData;
    }
}
</script>