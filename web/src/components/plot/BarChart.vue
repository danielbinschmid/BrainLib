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
import { Plot, DataFrameRow, DataFrameEntry, getRows } from "@/data/Plot";

@Component({
    name: "BarChart",
})
export default class BarChart extends Vue {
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
        data: (number | null)[];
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
                categories: this.xAxisCategories,
                title: {
                    text: this.getXAxisInput(),
                },
            },
            yaxis: {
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
     * Getter for the x-axis categories.
     *
     * @returns an array with categories
     */
    private get xAxisCategories(): string[] {
        let categories: string[] = [];

        const filteredRows: {
            keys: DataFrameRow;
            metrics: DataFrameRow;
        }[] = getRows(
            this.dataFrame,
            [this.getXAxisInput(), this.getYAxisInput()],
            [this.getMetricToCompareInput()],
            [{ entries: this.getRemainderConfigInput() }]
        );

        for (const rows of filteredRows) {
            categories.push(rows.keys.entries[this.getXAxisInput()].value);
        }

        return categories;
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
        data: (number | null)[];
    }[] {
        const allSeries: { name: string; data: (number | null)[] }[] = [];

        for (let value of this.getMetricToCompareDependingInput()) {
            if (value != undefined && value != null && value != "") {
                allSeries.push(
                    this.addSeries(value.toString(), this.getSeriesData(value))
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
        data: (number | null)[]
    ): { name: string; data: (number | null)[] } {
        return {
            name: name,
            data: data,
        };
    }

    /**
     * Get the data for a series.
     *
     * @param value of the depending input.
     * @returns the data of a series
     */
    private getSeriesData(
        value: string | number | boolean | string[] | number[] | boolean[]
    ): (number | null)[] {
        let seriesData: (number | null)[] = [];

        const filteredRows: {
            keys: DataFrameRow;
            metrics: DataFrameRow;
        }[] = getRows(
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
                seriesData.push(rows.keys.entries[this.getYAxisInput()].value);
            }
        }

        return seriesData;
    }
}
</script>
