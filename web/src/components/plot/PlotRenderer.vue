<template>
    <div v-if="dataFrame != undefined && plot != undefined">
        <heat-map
            v-if="plot.type == 'Heat Map'"
            @cacheSeries="cacheSeries"
            :isLoaded="isLoaded"
            :dataFrame="dataFrame"
            :plot="plot"
        />
        <scatter-plot
            v-if="plot.type == 'Scatter Plot'"
            @cacheSeries="cacheSeries"
            :isLoaded="isLoaded"
            :dataFrame="dataFrame"
            :plot="plot"
        />
        <bar-chart
            v-if="plot.type == 'Bar Chart'"
            @cacheSeries="cacheSeries"
            :isLoaded="isLoaded"
            :dataFrame="dataFrame"
            :plot="plot"
        />
        <line-chart
            v-if="plot.type == 'Line Chart'"
            @cacheSeries="cacheSeries"
            :isLoaded="isLoaded"
            :dataFrame="dataFrame"
            :plot="plot"
        />
        <confusion-matrix
            v-if="plot.type == 'Confusion Matrix'"
            @cacheSeries="cacheSeries"
            :isLoaded="isLoaded"
            :dataFrame="dataFrame"
            :plot="plot"
        />
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import * as api from "../../data/api";
import { Component, Prop, Watch } from "vue-property-decorator";
import { Plot } from "../../data/Plot";
import ConfusionMatrix from "./ConfusionMatrix.vue";
import LineChart from "./LineChart.vue";
import HeatMap from "./HeatMap.vue";
import { getDataFrame, getExecution } from "../../api";
import ScatterPlot from "./ScatterPlot.vue";
import BarChart from "./BarChart.vue";

/**
 * Component for rendering the different plots, depending on the selected type on the Web UI.
 */
@Component({
    name: "PlotRenderer",
    components: {
        ConfusionMatrix,
        LineChart,
        HeatMap,
        BarChart,
        ScatterPlot,
    },
})
export default class PlotRenderer extends Vue {
    /**
     * Type of plot (e.g. line chart), which should be rendered by the PlotRenderer.
     */
    @Prop({ type: Object })
    plot!: Plot;

    @Prop()
    cachedSeries!: any;

    @Prop()
    loaded!: boolean;

    private isLoaded = false;

    @Watch("loaded")
    private load(): void {
        if (this.loaded) {
            this.isLoaded = true;
        }else {
            this.isLoaded = false
        }
    }
    /**
     * Data frame containing the data for plot rendering.
     */
    private dataFrame: api.DataFrame | null = null;

    private cacheSeries(cachedSeries: any): void {
        this.$emit("cacheSeries", cachedSeries);
    }
    /**
     * Get the id of the data frame.
     *
     * @returns the id of the data frame
     */
    private async getDataFrameID(): Promise<string | undefined> {
        if (
            this.plot != undefined &&
            this.plot.executionID != "" &&
            this.plot.executionID != undefined
        ) {
            const execution = await getExecution(this.plot.executionID);
            return execution?.dataFrameID ?? undefined;
        } else {
            return undefined;
        }
    }

    /**
     * Updates the data frame.
     */
    @Watch("plot", {deep: true})
    private async updateDataFrame(): Promise<void> {
        const dataFrameId = await this.getDataFrameID();
        if (this.plot != undefined && dataFrameId != undefined) {
            this.dataFrame = (await getDataFrame(dataFrameId)) ?? null;
        }
    }

    /**
     * Vue mounted(): https://v3.vuejs.org/api/options-lifecycle-hooks.html#mounted
     */
    private async mounted(): Promise<void> {
        this.updateDataFrame();
    }
}
</script>
