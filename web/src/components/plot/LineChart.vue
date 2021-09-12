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
import { IPlot } from "../../data/Plot";
import * as form from "./form";
import * as api from "../../data/api";

/**
 * Line chart example using apex chart
 */
@Component({
    name: "LineChart",
})
export default class LineChart extends Vue {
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

    private padding = 30;

    /**
     * Series data to be shown in the plot.
     */
    private allSeriesData: {
        name: string;
        data: { x: string; y: number }[];
    }[] = this.getAllSeries();

    /**
     * Getter for the series
     */
    private get series() {
        return this.allSeriesData;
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
                text: this.plot.name,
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
                categories: this.getXAxisColumn(),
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
     * Get the type of the metric to compare input.
     *
     * @returns the type of the metric to compare input
     */
    private getMetricToCompareType():
        | "str"
        | "int"
        | "float"
        | "bool"
        | "List[str]"
        | "List[int]"
        | "List[float]"
        | "List[bool]" {
        return this.dataFrame.dataType[this.getMetricToCompareInput()];
    }

    /**
     * Get the type of the x-axis input.
     *
     * @returns the type of the x-axis input
     */
    private getXAxisType():
        | "str"
        | "int"
        | "float"
        | "bool"
        | "List[str]"
        | "List[int]"
        | "List[float]"
        | "List[bool]" {
        return this.dataFrame.dataType[this.getXAxisInput()];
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
     * Get the data frame column of the selected metric to compare.
     *
     * @returns the data frame column of the selected metric to compare
     */
    private getMetricToCompareColumn(): (
        | string
        | number
        | boolean
        | string[]
        | number[]
        | boolean[]
    )[] {
        return form.getColumn(this.dataFrame, this.getMetricToCompareInput());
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
     * Get the data frame column of the selected x-axis metric.
     *
     * @returns the data frame column of the selected x-axis metric
     */
    private getXAxisColumn(): (
        | string
        | number
        | boolean
        | string[]
        | number[]
        | boolean[]
    )[] {
        return form.getColumn(this.dataFrame, this.getXAxisInput());
    }

    /**
     * Returns the sorted series array.
     */
    private sortedSeries(): {
        name: string;
        data: { x: string; y: number }[];
    }[] {
        return this.getAllSeries().sort();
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

        for (let col of form.filterDataNoDuplicates(
            this.getMetricToCompareColumn()
        )) {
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
     * Get the data for a series by series name / y-axis value.
     *
     * @param value of the y-axis and name of the series
     * @returns the data of a series
     */
    private getSeriesData(
        value: string | number | boolean | string[] | number[] | boolean[]
    ): { x: string; y: number }[] {
        let seriesData: { x: string; y: number }[] = [];

        for (let data of this.dataFrame.data) {
            if (
                this.getYAxisInput() != "undefined" &&
                this.getXAxisInput() != "undefined" &&
                this.getMetricToCompareInput() != "undefined"
            )
                if (data[this.getMetricToCompareInput()] == value) {
                    let x = data[this.getXAxisInput()];
                    let y = data[this.getYAxisInput()];

                    if (
                        x != undefined &&
                        x != "" &&
                        y != undefined &&
                        y != ""
                    ) {
                        if (this.getYAxisType() == "int") {
                            seriesData.push({
                                x: x.toString(),
                                y: parseInt(y.toString()),
                            });
                        } else if (this.getYAxisType() == "float") {
                            seriesData.push({
                                x: x.toString(),
                                y: parseFloat(y.toString()),
                            });
                        }
                    }
                }
        }

        return seriesData;
    }
}
</script>
