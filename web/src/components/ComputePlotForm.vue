<template>
	<div>
		<v-row>
			<v-col cols="12" md="4">
				<v-autocomplete
					v-model="value"
					:items="plotTypes"
					dense
					filled
					color="accent"
					item-color="accent"
					label="Type of Plot"
				>
				</v-autocomplete>

				<v-autocomplete
					v-model="value"
					:items="xAxisMetrics"
					dense
					filled
					color="accent"
					item-color="accent"
					label="x-Axis Metric"
				>
				</v-autocomplete>

				<v-autocomplete
					v-model="value"
					:items="yAxisMetrics"
					dense
					filled
					color="accent"
					item-color="accent"
					label="y-Axis Metric"
				>
				</v-autocomplete>
			</v-col>
		</v-row>
	</div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";

/**
 * Main component of the plots' form for the Web UI.
 */
@Component({
	name: "ComputePlotForm",
})
export default class ComputePlotForm extends Vue {
	private value = null;

	/**
	 * Getter for the available types of plots.
	 */
	get plotTypes(): string[] {
		return ["Line Chart", "Bar-Chart", "Scatter", "Pie"];
	}
	/**
	 * Getter for the available data for the x-axis.
	 */
	get xAxisMetrics(): string[] {
		return ["Dimension", "Training Size", "n"];
	}
	/**
	 * Getter for the available data for the y-axis.
	 */
	get yAxisMetrics(): string[] {
		return ["Accuracy", "Similarity", "Probability (%)"];
	}
}
</script>