<template>
    <div>
        <heat-map
            v-if="plot.type == 'Heat Map'"
            :dataFrame="dataFrame"
            :plot="plot"
        />
        <scatter-plot
            v-if="plot.type == 'Scatter Plot'"
            :dataFrame="dataFrame"
            :plot="plot"
        />
        <bar-chart
            v-if="plot.type == 'Bar Chart'"
            :dataFrame="dataFrame"
            :plot="plot"
        />
        <line-chart
            v-if="plot.type == 'Line Chart'"
            :dataFrame="dataFrame"
            :plot="plot"
        />
        <confusion-matrix
            v-if="plot.type == 'Confusion Matrix'"
            :dataFrame="dataFrame"
            :plot="plot"
        />
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import * as api from "../../data/api";
import { Component, Prop } from "vue-property-decorator";
import { Plot } from "../../data/Plot";
import { getExampleDataFrame } from "../../data/ExampleDataFrames";
import ConfusionMatrix from "./ConfusionMatrix.vue";
import LineChart from "./LineChart.vue";
import HeatMap from "./HeatMap.vue";
import { getDataFrame } from "../../api";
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

    /**
     * Data frame containing the data for plot rendering.
     */
    dataFrame: api.DataFrame = getExampleDataFrame();

    /**
     * Data frame containing the data for plot rendering.
     */
    private selectedDataFrame: api.DataFrame = {
        id: "",
        data: [],
        dataType: {},
    };

    /**
     * Get the id of the data frame.
     *
     * @returns the id of the data frame
     */
    private getDataFrameID(): string {
        return String(this.plot.data["DataFrame"]) ?? "";
    }

    /**
     * Get the data frame.
     */
    private async requestDataFrame(): Promise<void> {
        if (this.plot != undefined) {
            this.selectedDataFrame = (await getDataFrame(
                this.getDataFrameID()
            )) ?? {
                id: "",
                data: [],
                dataType: {},
            };
        }
    }

    /**
     * Vue mounted(): https://v3.vuejs.org/api/options-lifecycle-hooks.html#mounted
     */
    private async mounted(): Promise<void> {
        this.requestDataFrame();
    }
}
</script>
