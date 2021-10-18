<template>
    <div>
        <apexchart
            type="bar"
            :options="chartOptions"
            :series="allSeriesData"
        ></apexchart>
    </div>
</template>
<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch} from "vue-property-decorator";
import { DataFrame } from "@/data/api";
import * as form from "./form";
import { Plot, DataFrameRow, RemainderConfig, getRows } from "@/data/Plot";
import { component } from "vue/types/umd";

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
    }[] = [{name: "default", data: [0]}];

    @Watch("plot.cachedSeries")
    private onCacheChange(): void {
        this.onLoadChange();
    }

    @Watch("isLoaded")
    private async onLoadChange(): Promise<void> {
        this.isLoadedLocal = this.isLoaded;
        if (this.isLoadedLocal) {
            if (!this.plot.cachedSeries) {
                this.allSeriesData = ((await this.computeSeries()) ?? [{name: "default", data: [0]}]);
                this.plot.cachedSeries = this.allSeriesData;
                this.$emit("cacheSeries", this.allSeriesData);
                this.isLoadedLocal = false;
                this.updateCategories();
            }else {
                this.isLoadedLocal = false;
                this.updateCategories();
                this.allSeriesData = this.plot.cachedSeries;
            }
        }else {
            if (!this.plot.cachedSeries) {
                this.allSeriesData = [{name: "default", data: [0]}];
            } else {
                this.updateCategories();
                this.allSeriesData = this.plot.cachedSeries;
            }
            
        }
    }

    private async computeSeries(): Promise<any> {
        this.filteredRows = getRows(
                    this.dataFrame,
                    [this.getXAxisInput()],
                    [this.getYAxisInput()],
                    this.getRemainderConfigInput()
                )
        return this.getAllSeries();
    }

    private mounted(): void {
        this.onLoadChange();
    }

    private updateCategories(): void {
        let categories: string[] = [];
        

        if (this.plot.cachedSeries) {
            for (const mhm of this.plot.cachedSeries) {
            if (mhm) {
                categories.push(mhm.name as string);
            }
            
            }
        }

        this.xAxisCategories = categories;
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
                animations: {
                    enabled: false,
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
    private xAxisCategories: string[] = [];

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
    @Prop()
    private isLoaded = false;

    private isLoadedLocal = false;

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
        for (let value of form.filterDataNoDuplicates(this.getXAxisColumn())) {
            if (value != undefined && value != null && value != "") {
                allSeries.push(
                    this.addSeries(value.toString(), this.getSeriesData(value))
                );
            }
        }

        return allSeries;
    }

    /**
     * Get the data frame column of the selected y-axis metric.
     *
     * @returns the data frame column of the selected y-axis metric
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

    private filteredRows: {
            keys: DataFrameRow;
            metrics: DataFrameRow;
        }[] = [];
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


        for (const rows of this.filteredRows) {
            if (
                rows.keys.entries[this.getXAxisInput()].value ==
                value
            ) {
                seriesData.push(rows.metrics.entries[this.getYAxisInput()].value);
            }
        }

        return seriesData;
    }
}
</script>
