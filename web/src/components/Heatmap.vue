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
import { IPlot, DataFrameEntry, getRows } from "../data/Plot";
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

    private allSeriesData: {
        name: string;
        data: { x: string; y: number }[];
    }[] = this.getAllSeries();

    /**
     * Getter for the series of data.
     *
     * @returns a series of data
     */
    private get series() {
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
        | "String"
        | "Int"
        | "Float"
        | "Bool"
        | "List[string]"
        | "List[int]"
        | "List[float]"
        | "List[bool]" {
        return this.dataFrame.dataType[this.getMetricToCompareInput()];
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
     * Get all series data.
     *
     * @returns a list of all seires
     */
    private getAllSeries(): {
        name: string;
        data: { x: string; y: number }[];
    }[] {
        const allSeries: { name: string; data: { x: string; y: number }[] }[] =
            [];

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
                if (data[this.getYAxisInput()] == value) {
                    let x = data[this.getXAxisInput()];
                    let metricToCompare = data[this.getMetricToCompareInput()];

                    if (
                        x != undefined &&
                        x != "" &&
                        metricToCompare != undefined &&
                        metricToCompare != ""
                    ) {
                        if (this.getMetricToCompareType() == "Int") {
                            seriesData.push({
                                x: x.toString(),
                                y: parseInt(metricToCompare.toString()),
                            });
                        } else if (this.getMetricToCompareType() == "Float") {
                            seriesData.push({
                                x: x.toString(),
                                y: parseFloat(metricToCompare.toString()),
                            });
                        }
                    }
                }
        }

        return seriesData;
    }
}
</script>