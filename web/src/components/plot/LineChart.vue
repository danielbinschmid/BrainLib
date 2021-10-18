<template>
    <div>
        <div ref="linechart">
            <apexchart
                type="line"
                :options="chartOptions"
                :series="allSeriesData"
            ></apexchart>
        </div>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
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
    @Prop()
    private isLoaded = false;

    private isLoadedLocal = false;

    @Watch("isLoaded")
    private async onLoadChange(): Promise<void> {
        this.isLoadedLocal = this.isLoaded;
        if (this.isLoadedLocal) {
            if (!this.plot.cachedSeries) {
                this.allSeriesData = ((await this.computeSeries()) ?? [{name: "default", data: [0]}]);
                this.plot.cachedSeries = this.allSeriesData;
                this.$emit("cacheSeries", this.allSeriesData);
                this.isLoadedLocal = false;
            } else {
                this.isLoadedLocal = false;
                this.allSeriesData = this.plot.cachedSeries;
            }
        } else {
            if (!this.plot.cachedSeries) {
                this.allSeriesData = [];
            } else {
                this.allSeriesData = this.plot.cachedSeries;
            }
        }
    }
    /**
     * Saves all rows filtered with the remainder config.
     */
    private filteredRows: {
        keys: DataFrameRow;
        metrics: DataFrameRow;
    }[] = [];

    private async computeSeries(): Promise<any> {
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
        return this.getAllSeries();
    }

    private mounted() {
        this.onLoadChange();
    }

    @Watch("plot.cachedSeries")
    private onCacheChange(): void {
        this.onLoadChange();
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
                animations: {
                    enabled: false,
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
                type: "numeric",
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
    private getOtherConfigs(): string | null {
        let yAxisInput = this.plot.data["Other config"];
        if (yAxisInput != undefined) {
            return yAxisInput.toString();
        } else {
            return null;
        }
    }

    /**
     * Get the selected Metric to Compare input.
     *
     * @returns the value of the selected Metric to Compare input or "undefined" if Metric to Compare input is undefined
     */
    private getYAxisInput(): string {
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
            let seriesData: { x: string; y: number }[] = [];
            for (const rows of this.filteredRows) {
                seriesData.push({
                    x: rows.keys.entries[this.getXAxisInput()].value,
                    y: rows.metrics.entries[this.getYAxisInput()].value,
                });
            }
            allSeries.push(this.addSeries("Line Chart", seriesData));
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
            const optConfig = this.getOtherConfigs();
            if (optConfig != null) {
                if (rows.keys.entries[optConfig].value == value) {
                    seriesData.push({
                        x: rows.keys.entries[this.getXAxisInput()].value,
                        y: rows.metrics.entries[this.getYAxisInput()].value,
                    });
                }
            }
        }
        return seriesData;
    }
}
</script>
