<template>
	<div>
		<v-expand-transition>
			<v-card
				:ripple="false"
				class="pa-md-4 mx-auto"
				v-if="index < numberOfPlots"
				@click.stop="$emit('update:minimized', !minimized)"
			>
				<v-card-title>
					<v-tooltip top>
						<template v-slot:activator="{ on, attrs }">
							<span
								class="card-title-flex-box"
								v-bind="attrs"
								v-on="on"
								>{{ name }}</span
							>
						</template>
						<span>{{ name }}</span>
					</v-tooltip>
					<v-btn icon color="accent">
						<v-icon v-show="!minimized">mdi-window-minimize</v-icon>
						<v-icon v-show="minimized">mdi-window-maximize</v-icon>
					</v-btn>
				</v-card-title>
				<div
					v-show="!minimized"
					@click.stop="$emit('update:activePlot', plot)"
				>
					<div class="plot-no-events">
						<plot-renderer :plotType="plotType" />
					</div>
				</div>
			</v-card>
		</v-expand-transition>
	</div>
</template>

<script lang="ts">
import Vue from "vue";
import { Prop } from "vue-property-decorator";
import Component from "vue-class-component";
import PlotRenderer from "../components/PlotRenderer.vue";
import { IPlot } from "../data/Plot";
import { PlotType } from "../components/PlotType";

/**
 * Component of the plot cards for the Web UI.
 */
@Component({
	name: "PlotCard",
	components: {
		PlotRenderer,
	},
})
export default class PlotCard extends Vue {
	@Prop({ type: Number })
	index!: number;

	@Prop({ type: Number })
	numberOfPlots!: number;

	@Prop({ type: String })
	name!: string;

	@Prop({ type: Boolean })
	minimized!: boolean;

	@Prop({ type: Object })
	plot!: IPlot;

	@Prop({ type: Object })
	activePlot!: IPlot;

	@Prop({ type: Object })
	plotType!: PlotType;
}
</script>
<style>
.plot-no-events {
	cursor: not-allowed;
	pointer-events: none;
}
.card-title-flex-box {
	flex: 1 0 0px;
	overflow: hidden;
	text-overflow: ellipsis;
	white-space: nowrap;
}
</style>