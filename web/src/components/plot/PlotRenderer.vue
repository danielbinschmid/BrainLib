<template>
    <div>
        <line-chart v-if="plot.type == 'Line Chart'" />
        <confusion-matrix
            v-if="plot.type == 'Confusion Matrix'"
            :dataFrame="dataFrame"
            :plot="plot"
        />
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import * as api from "../../data/api";
import ConfusionMatrix from "./ConfusionMatrix.vue";
import { IPlot } from "../../data/Plot";
import LineChart from "./LineChart.vue";
/*import Component from "vue-class-component";
import { Prop, Watch } from "vue-property-decorator";
import ConfusionMatrix from "../components/ConfusionMatrix.vue";
import { IPlot } from "../data/Plot";
import * as api from "../data/api";*/

/**
 * Component for rendering the different plots, depending on the selected type on the Web UI.
 */
@Component({
    name: "PlotRenderer",
    components: {
        ConfusionMatrix,
    },
})
export default class PlotRenderer extends Vue {
    /**
     * Type of plot (e.g. line chart), which should be rendered by the PlotRenderer.
     */
    @Prop({ type: Object })
    plot!: IPlot;

    /**
     * Data frame containing the data for plot rendering.
     */
    @Prop()
    dataFrame!: api.DataFrame;

    @Watch("this.plot.type")
    test(): void {
        console.log(this.plot.type);
    }
}
</script>
