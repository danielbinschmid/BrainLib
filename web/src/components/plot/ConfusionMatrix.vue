<template>
    <div>
        <apexchart
            type="heatmap"
            :options="chartOptions"
            :series="allSeriesData"
        ></apexchart>
    </div>
</template>
<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import { Plot, DataFrameRow, RemainderConfig, getRows } from "@/data/Plot";
import * as form from "./form";
import * as api from "../../data/api";

@Component({
    name: "ConfusionMatrix",
})
export default class ConfusionMatrix extends Vue {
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

    /**
     * Saves all series data in this variable.
     */
    private allSeriesData: {
        name: string;
        data: { x: string; y: number }[];
    }[] = [];

    /**
     * Saves all rows filtered with the remainder config.
     */
    private filteredRows: {
        keys: DataFrameRow;
        metrics: DataFrameRow;
    }[] = [];
    
    @Prop()
    private isLoaded = false;

    private isLoadedLocal = false;


    @Watch("plot.cachedSeries")
    private onCacheChange(): void {
        this.onLoadChange();
    }


    @Watch("isLoaded")
    private async onLoadChange(): Promise<void> {
        this.isLoadedLocal = this.isLoaded;
        if (this.isLoadedLocal) {
            if (!this.plot.cachedSeries) {
                this.allSeriesData = ((await this.computeSeries()) ?? []);
                this.plot.cachedSeries = this.allSeriesData;
                this.$emit("cacheSeries", this.allSeriesData);
                this.isLoadedLocal = false;
            }else {
                this.isLoadedLocal = false;
                this.allSeriesData = this.plot.cachedSeries;
            }
        }else {
            if (!this.plot.cachedSeries) {
                this.allSeriesData = [];
            } else {
                this.allSeriesData = this.plot.cachedSeries;
            }
        }
    }

    private async computeSeries(): Promise<any> {
        this.filteredRows = getRows(
                    this.dataFrame,
                    [this.getXAxisInput(), this.getYAxisInput()],
                    [this.getMetricToCompareInput()],
                    this.getRemainderConfigInput()
                );
        return this.getAllSeries();
    }
    private mounted(): void {
        this.onLoadChange();
    }

    @Prop()
    private cachedSeries!: { name: string;
        data: { x: string; y: number }[];
    }[];

    private displayedSeries:  { name: string;
        data: { x: string; y: number }[];
    }[] = []
    /**
     * Getter for the chart options.
     *
     * @returns the chart options
     */
    private get chartOptions() {
        return {
            chart: {
                type: "heatmap",
                animations: {
                    enabled: false,
                },
            },
            stroke: {
                width: 1,
                colors: [
                    this.$vuetify.theme.currentTheme.secondary?.toString(),
                ],
            },
            title: {
                text: this.plot.name,
                align: "center",
                offsetY: 20,
            },
            grid: {
                padding: {
                    top: 10,
                    right: 10,
                    left: 10,
                },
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
                title: {
                    text: this.getXAxisInput(),
                },
            },
            yaxis: {
                title: {
                    text: this.getYAxisInput(),
                },
            },
        };
    }

    /**
     * Get the selected x-axis input.
     *
     * @returns the value of the selected x-axis input or "undefined" if x-axis input is undefined
     */
    private getXAxisInput(): string {
        let xAxisInput = this.plot.data["Horizontal"];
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
        let yAxisInput = this.plot.data["Vertical"];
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
        let metricToCompareInput = this.plot.data["Metric"];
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

        const cols = form.filterDataNoDuplicates(this.getYAxisColumn());
        cols.sort();
        for (let col of cols) {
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

        for (const rows of this.filteredRows) {
            if (rows.keys.entries[this.getYAxisInput()].value == value) {
                seriesData.push({
                    x: String(rows.keys.entries[this.getXAxisInput()].value),
                    y: rows.metrics.entries[this.getMetricToCompareInput()]
                        .value,
                });
            }
        }
        seriesData.sort((a, b) => {
            return a.x < b.x ? -1 : a.x == b.x ? 0 : 1
        });
        return seriesData;
    }
}
</script>
