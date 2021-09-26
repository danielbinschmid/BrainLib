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
import {
    Plot,
    DataFrameEntry,
    getRows,
    DataFrameRow,
    RemainderConfig,
} from "../../data/Plot";
import * as form from "./form";
import * as api from "../../data/api";
import {
    getSimpleExampleDataFrame,
    getExampleDataFrame,
} from "../../data/ExampleDataFrames";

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
    @Prop()
    plot!: Plot;

    /**
     * Data frame which contains the needed data for rendering the plot.
     */
    @Prop()
    dataFrame!: api.DataFrame;

    private padding = 30;

    /**
     * Saves all rows filtered with the remainder config.
     */
    private filteredRows: {
        keys: DataFrameRow;
        metrics: DataFrameRow;
    }[] = [];

    /**
     * Saves all series data in this variable.
     */
    private allSeriesData: {
        name: string;
        data: number[];
    }[] = [];

    /**
     * Getter for the series of data.
     *
     * @returns a series of data
     */
    private get series(): {
        name: string;
        data: number[];
    }[] {
        this.filteredRows = getRows(
            this.dataFrame,
            [this.getXAxisInput(), this.getYAxisInput()],
            [this.getMetricToCompareInput()],
            [{ entries: this.getRemainderConfigInput() }]
        );
        this.allSeriesData = this.getAllSeries();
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
                text: this.plot.data["Name of Plot"],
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
                categories: this.getXCategories,
                showAlways: true,
                title: {
                    text: this.getXAxisInput(),
                },
            },
            yaxis: {
                floating: false,
                decimalsInFloat: 3,
                title: {
                    text: this.getYAxisInput(),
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

    /**
     * Getter for the x-axis categories.
     *
     * @returns the array of x-axis categories
     */
    private get getXCategories(): string[] {
        const xCategories: string[] = [];

        for (const row of this.getSortedFilteredRows()) {
            xCategories.push(
                String(row.keys.entries[this.getXAxisInput()].value)
            );
        }

        return xCategories;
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
     * Sort the filtered rows array.
     *
     * @returns a sorted filtered rows array
     */
    private getSortedFilteredRows(): {
        keys: DataFrameRow;
        metrics: DataFrameRow;
    }[] {
        return this.filteredRows;
    }

    /**
     * Get all series data.
     *
     * @returns a list of all series
     */
    private getAllSeries(): {
        name: string;
        data: number[];
    }[] {
        const allSeries: {
            name: string;
            data: number[];
        }[] = [];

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
        data: number[]
    ): { name: string; data: number[] } {
        return {
            name: name,
            data: data,
        };
    }

    /**
     * Get the data for a series by series name / y-axis value.
     *
     * @param value of the y-axis and name of the series
     * @returns the data of a series
     */
    private getSeriesData(
        value: string | number | boolean | string[] | number[] | boolean[]
    ): number[] {
        let seriesData: number[] = [];
        for (const row of this.getSortedFilteredRows()) {
            if (
                row.metrics.entries[this.getMetricToCompareInput()].value ==
                value
            ) {
                seriesData.push(row.keys.entries[this.getYAxisInput()].value);
            }
        }

        return seriesData;
    }
}
</script>
