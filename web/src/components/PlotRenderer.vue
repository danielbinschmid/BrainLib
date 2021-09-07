<template>
	<div>
		<component v-bind:is="plot.type"></component>
	</div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import { Prop } from "vue-property-decorator";
import LineChart from "../components/LineChart.vue";
import ConfusionMatrix from "../components/ConfusionMatrix.vue"
import {IPlot} from "../data/Plot"

/**
 * Component for rendering the different plots, depending on the selected type on the Web UI.
 */
@Component({
	name: "PlotRenderer",
	components: {
		LineChart,
        ConfusionMatrix,
	},
})
export default class PlotRenderer extends Vue {
    /**
     * Type of plot (e.g. line chart), which should be rendered by the PlotRenderer.
     */
	@Prop({ type: Object })
	plot!: IPlot;
}
</script>
