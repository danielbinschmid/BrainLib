<template>
	<div>
		<v-expand-transition>
			<v-card class="pa-md-4 mx-auto" v-if="index < numberOfPlots">
				<v-card-title>
					<span>{{ name }}</span>
					<v-spacer></v-spacer>
					<v-btn
						icon
						color="accent"
						@click="$emit('update:minimized', !minimized)"
					>
						<v-icon v-if="!minimized">mdi-window-minimize</v-icon>
						<v-icon v-else>mdi-window-maximize</v-icon>
					</v-btn>
				</v-card-title>
				<div
					v-show="!minimized"
					@click="$emit('update:activePlot', plot)"
				>
					<simple-line-chart />
				</div>
			</v-card>
		</v-expand-transition>
	</div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import SimpleLineChart from "../components/SimpleLineChart.vue";

/**
 * Component of the plot cards for the Web UI.
 */
@Component({
	name: "PlotCard",
	props: {
		index: Number,
		numberOfPlots: Number,
		name: String,
		minimized: Boolean,
		plot: Object,
		activePlot: Object,
	},
	components: {
		SimpleLineChart,
	},
})
export default class PlotCard extends Vue {}
</script>