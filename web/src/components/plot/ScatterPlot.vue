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
import { Component, Prop, Watch } from "vue-property-decorator";
import * as form from "../../components/plot/form";
import { DataFrame } from "@/data/api";
import { Plot, DataFrameRow, RemainderConfig, getRows } from "@/data/Plot";

@Component({
    name: "ScatterPlot",
})
export default class ScatterPlot extends Vue {
    private get optionalColumnChips(): (
        | string
        | number
        | boolean
        | string[]
        | number[]
        | boolean[]
    )[] {
        let columnChips: (
            | string
            | number
            | boolean
            | string[]
            | number[]
            | boolean[]
        )[] = [];
        const optConfig = this.getOtherConfigs();
        if (optConfig != null) {
            for (const chip of this.plot.data[optConfig]) {
                columnChips.push(chip);
            }
            return columnChips;
        } else {
            return columnChips;
        }
    }

    preFilter(): void {
        const optColumn = this.getOtherConfigs();
        if (
            optColumn &&
            this.dataFrame &&
            this.optionalColumnChips.length != 0
        ) {
            let data: {
                [name: string]:
                    | string
                    | number
                    | boolean
                    | string[]
                    | number[]
                    | boolean[];
            }[] = [];
            for (const row of this.dataFrame.data) {
                let passed = false;
                for (const chip of this.optionalColumnChips) {
                    if (row[optColumn] == chip) {
                        passed = true;
                    }
                }
                if (passed) {
                    data.push(row);
                }
            }
            this.dataFrame.data = data;
        }
    }
    /**
     * Data about the plot, which should be rendered.
     */
    @Prop()
    plot!: Plot;

    @Prop()
    private isLoaded = false;

    private isLoadedLocal = false;

    @Watch("isLoaded")
    private onLoadChange(): void {
        this.isLoadedLocal = this.isLoaded;
    }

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
    }[] = [];

    private filteredRows: {
        keys: DataFrameRow;
        metrics: DataFrameRow;
    }[] = [];

    /**
     * Getter for the series.
     *
     * @returns the series
     */
    private get series(): {
        name: string;
        data: [x: number, y: number][];
    }[] {
        if (this.isLoadedLocal) {
            if (!this.plot.cachedSeries) {
                this.preFilter();
                const optConfig = this.getOtherConfigs();
                if (optConfig != null) {
                    this.filteredRows = getRows(
                        this.dataFrame,
                        [this.getXAxisInput(), optConfig],
                        [this.getYAxisInput()],
                        this.getRemainderConfigInput()
                    );
                } else {
                    this.filteredRows = getRows(
                        this.dataFrame,
                        [this.getXAxisInput()],
                        [this.getYAxisInput()],
                        this.getRemainderConfigInput()
                    );
                }
                this.allSeriesData = this.getAllSeries();
                this.plot.cachedSeries = this.allSeriesData;
                this.$emit("cacheSeries", this.allSeriesData);
                this.isLoadedLocal = false;
                return this.allSeriesData;
            } else {
                this.isLoadedLocal = false;
                return this.plot.cachedSeries;
            }
        } else {
            if (!this.plot.cachedSeries) {
                return [];
            } else {
                return this.plot.cachedSeries;
            }
        }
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
                animations: {
                    enabled: false,
                },
            },
            title: {
                text: this.plot.name,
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
        let yAxisInput = this.plot.data["y-Axis"];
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
    private getOtherConfigs(): string | null {
        let metricToCompareInput = this.plot.data["Other config"];
        if (metricToCompareInput != undefined) {
            return metricToCompareInput.toString();
        } else {
            return null;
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
        if (this.getOtherConfigs() != null) {
            for (let col of form.filterDataNoDuplicates(
                this.getOtherConfigsColumn()
            )) {
                if (col != undefined && col != "") {
                    allSeries.push(
                        this.addSeries(col.toString(), this.getSeriesData(col))
                    );
                }
            }
        } else {
            let seriesData: [x: number, y: number][] = [];
            for (const rows of this.filteredRows) {
                seriesData.push([
                    rows.keys.entries[this.getXAxisInput()].value,
                    rows.metrics.entries[this.getYAxisInput()].value,
                ]);
            }
            allSeries.push(this.addSeries("Scatter Plot", seriesData));
        }

        return allSeries;
    }

    /**
     * Get the data frame column of the selected y-axis metric.
     *
     * @returns the data frame column of the selected y-axis metric
     */
    /**
     * Get the data frame column of the selected y-axis metric.
     *
     * @returns the data frame column of the selected y-axis metric
     */
    private getOtherConfigsColumn(): (
        | string
        | number
        | boolean
        | string[]
        | number[]
        | boolean[]
    )[] {
        const optConfig = this.getOtherConfigs();
        if (optConfig) {
            return form.getColumn(this.dataFrame, optConfig);
        } else {
            return [];
        }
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
     * Get the data for a series by series name / yaxis value.
     *
     * @param value of the y-axis and name of the series
     * @returns the data of a series
     */
    private getSeriesData(
        value: string | number | boolean | string[] | number[] | boolean[]
    ): [x: number, y: number][] {
        let seriesData: [x: number, y: number][] = [];
        for (const rows of this.filteredRows) {
            const optConfig = this.getOtherConfigs();
            if (optConfig != null) {
                if (rows.keys.entries[optConfig].value == value) {
                    seriesData.push([
                        rows.keys.entries[this.getXAxisInput()].value,
                        rows.metrics.entries[this.getYAxisInput()].value,
                    ]);
                }
            }
        }
        return seriesData;
    }
}
</script>