<template>
	<div>
		<component v-bind:is="plotType"></component>
	</div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import { Prop } from "vue-property-decorator";
import LineChart from "./LineChart.vue";
import { PlotType } from "@/data/PlotType";

/**
 * Component for rendering the different plots, depending on the selected type on the Web UI.
 */
@Component({
	name: "PlotRenderer",
	components: {
		LineChart,
	},
})
export default class PlotRenderer extends Vue {
    /**
     * Type of plot (e.g. line chart), which should be rendered by the PlotRenderer.
     */
	@Prop({ type: String })
	plotType!: PlotType;
}
</script>
