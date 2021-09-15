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
import { IPlot } from "@/data/Plot";

@Component({
    name: "ScatterPlot",
})
export default class ScatterPlot extends Vue {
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

    private get chartOptions() {
        return {
            chart: {
                type: "scatter",
                zoom: {
                    enabled: true,
                    type: "xy",
                },
            },
            xaxis: {
                tickAmount: 10,
                labels: {
                    formatter: function (val: any) {
                        return parseFloat(val).toFixed(1);
                    },
                },
            },
            yaxis: {
                tickAmount: 7,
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
     * Get the input, which depends on Metric to Compare input.
     *
     * @returns the array of the input which depends on Metric to Compare input
     */
    private getMetricToCompareDependingInput(): (string | number | boolean)[] {
        let dependingInput = this.plot.data.get(this.getMetricToCompareInput());
        if (dependingInput != undefined) {
            return ["a" , "b"];
        } else {
            return [];
        }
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
     * Get the data for a series by ...
     *
     * @param value ...
     * @returns the data of a series
     */
    private getSeriesData(
        value: string | number | boolean | string[] | number[] | boolean[]
    ): [x: number, y: number][] {
        let seriesData: [x: number, y: number][] = [];

        for (let data of this.dataFrame.data) {
            if (
                this.getYAxisInput() != "undefined" &&
                this.getXAxisInput() != "undefined" &&
                this.getMetricToCompareInput() != "undefined"
            ) {
                if (data[this.getMetricToCompareInput()] == value) {
                    let x = data[this.getXAxisInput()];
                    let y = data[this.getYAxisInput()];

                    if (
                        x != undefined &&
                        x != "" &&
                        y != undefined &&
                        y != ""
                    ) {
                        if (
                            this.getXAxisType() == "int" &&
                            this.getYAxisType() == "int"
                        ) {
                            seriesData.push([
                                parseInt(x.toString()),
                                parseInt(y.toString()),
                            ]);
                        } else if (
                            this.getXAxisType() == "int" &&
                            this.getYAxisType() == "float"
                        ) {
                            seriesData.push([
                                parseInt(x.toString()),
                                parseFloat(y.toString()),
                            ]);
                        } else if (
                            this.getXAxisType() == "float" &&
                            this.getYAxisType() == "int"
                        ) {
                            seriesData.push([
                                parseFloat(x.toString()),
                                parseInt(y.toString()),
                            ]);
                        } else if (
                            this.getXAxisType() == "float" &&
                            this.getYAxisType() == "float"
                        ) {
                            seriesData.push([
                                parseFloat(x.toString()),
                                parseFloat(y.toString()),
                            ]);
                        }
                    }
                }
            }
        }
        return seriesData;
    }
}
</script>