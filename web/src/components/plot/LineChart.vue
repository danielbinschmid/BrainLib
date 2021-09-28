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
import { Component, Prop } from "vue-property-decorator";
import { Plot, RemainderConfig, getRows, DataFrameRow } from "../../data/Plot";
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
     * Plot which contains the needed data for rendering.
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
    }[] = [];

    /**
     * The padding for the plot.
     */
    private padding = 30;

    /**
     * Saves all rows filtered with the remainder config.
     */
    private filteredRows: {
        keys: DataFrameRow;
        metrics: DataFrameRow;
    }[] = [];

    private get series(): {
        name: string;
        data: { x: string; y: number }[];
    }[] {
        this.filteredRows = getRows(
            this.dataFrame,
            [this.getXAxisInput(), this.getYAxisInput()],
            [this.getMetricToCompareInput()],
            this.getRemainderConfigInput()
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
                    text: this.getMetricToCompareInput(),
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

    private getSortedFilteredRows(): {
        keys: DataFrameRow;
        metrics: DataFrameRow;
    }[] {
        return this.filteredRows;
    }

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
     * Get the selected x-axis input.
     *
     * @returns the value of the selected x-axis input or "undefined" if x-axis input is undefined
     */
    private getXAxisInput(): string {
        let xAxisInput = this.plot.data["x-Axis"];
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
        let yAxisInput = this.plot.data["Other configs"];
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
        let metricToCompareInput = this.plot.data["y-Axis"];
        if (metricToCompareInput != undefined) {
            return metricToCompareInput.toString();
        } else {
            return "undefined";
        }
    }

    /**
     * Get the data of the remainder config inputs.
     */
    private getRemainderConfigInput(): RemainderConfig[] {
        let remainderInput = this.plot.data["Duplicate value result"];
        if (remainderInput != undefined) {
            return remainderInput.result;
        } else {
            return [];
        }
    }

    /**
     * Get the data frame column of the selected y-axis metric.
     *
     * @returns the data frame column of the selected y-axis metric
     */
    private getYAxisColumn(): (
        | string
        | number
        | boolean
        | string[]
        | number[]
        | boolean[]
    )[] {
        return form.getColumn(this.dataFrame, this.getYAxisInput());
    }

    /**
     * Get all series data.
     *
     * @returns a list of all series
     */
    private getAllSeries(): {
        name: string;
        data: { x: string; y: number }[];
    }[] {
        const allSeries: {
            name: string;
            data: { x: string; y: number }[];
        }[] = [];

        for (let col of form.filterDataNoDuplicates(this.getYAxisColumn())) {
            if (col != undefined && col != "") {
                allSeries.push(
                    this.addSeries(col.toString(), this.getSeriesData(col))
                );
            }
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
        data: { x: string; y: number }[]
    ): { name: string; data: { x: string; y: number }[] } {
        return {
            name: name,
            data: data,
        };
    }

    /**
     * Get the data for a series by series name / yaxis value.
     *
     * @param value of the y-axis and name of the series
     * @returns the data of a series
     */
    private getSeriesData(
        value: string | number | boolean | string[] | number[] | boolean[]
    ): { x: string; y: number }[] {
        let seriesData: { x: string; y: number }[] = [];
        for (const rows of this.filteredRows) {
            if (rows.keys.entries[this.getYAxisInput()].value == value) {
                seriesData.push({
                    x: rows.keys.entries[this.getXAxisInput()].value,
                    y: rows.metrics.entries[this.getMetricToCompareInput()]
                        .value,
                });
            }
        }
        return seriesData;
    }
}
</script>
