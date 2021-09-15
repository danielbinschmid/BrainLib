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
    }[] = this.getAllSeries();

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
                categories: this.xaxisCategories,
            },
        };
    }

    /**
     * Getter for the x-axis categories.
     *
     * @returns an array with categories
     */
    private get xaxisCategories(): string[] {
        let categories: string[] = [];

        for (let data of this.dataFrame.data) {
            if (
                this.getYAxisInput() != "undefined" &&
                this.getXAxisInput() != "undefined" &&
                this.getMetricToCompareInput() != "undefined"
            ) {
                let x = data[this.getXAxisInput()];
                let metricToComapre = data[this.getMetricToCompareInput()];
                if (
                    x != undefined &&
                    x != null &&
                    x != "" &&
                    metricToComapre != undefined &&
                    metricToComapre != null &&
                    metricToComapre != ""
                ) {
                    categories.push(x.toString());
                }
            }
        }

        return categories;
    }

    /**
     * Get the selected y-axis input.
     *
     * @returns the value of the selected y-axis input or "undefined" if y-axis input is undefined
     */
    private getYAxisInput(): string {
        let yAxisInput = this.plot.data.get("y-Axis Metric");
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
        let xAxisInput = this.plot.data.get("x-Axis Metric");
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
        let metricToCompareInput = this.plot.data.get("Metric to Compare");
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
        let dependingInput = this.plot.data.get(this.getMetricToCompareInput());
        if (dependingInput != undefined) {
            return ["dependingInput"];
        } else {
            return [];
        }
    }

    /**
     * Get the type of the y-axis input.
     *
     * @returns the type of the y-axis input
     */
    private getYAxisType():
        | "str"
        | "int"
        | "float"
        | "bool"
        | "List[str]"
        | "List[int]"
        | "List[float]"
        | "List[bool]" {
        return this.dataFrame.dataType[this.getYAxisInput()];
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

        for (let data of this.dataFrame.data) {
            if (
                this.getYAxisInput() != "undefined" &&
                this.getXAxisInput() != "undefined" &&
                this.getMetricToCompareInput() != "undefined"
            ) {
                let x = data[this.getXAxisInput()];
                let metricToComapre = data[this.getMetricToCompareInput()];
                if (
                    x != undefined &&
                    x != null &&
                    x != "" &&
                    metricToComapre != undefined &&
                    metricToComapre != null &&
                    metricToComapre != ""
                ) {
                    let y = data[this.getYAxisInput()];
                    if (metricToComapre == value) {
                        if (y != undefined && y != null && y != "") {
                            if (this.getYAxisType() == "int") {
                                seriesData.push(parseInt(y.toString()));
                            } else if (this.getYAxisType() == "float") {
                                seriesData.push(parseFloat(y.toString()));
                            }
                        } else {
                            seriesData.push(null);
                        }
                    }
                }
            }
        }

        return seriesData;
    }
}
</script>