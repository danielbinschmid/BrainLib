<template>
	<div>
		<compute-plot-form :compute="addMoreExamplePlots" />

		<v-container fluid>
			<v-row>
				<v-col
					class="shrink"
					v-for="(plot, index) in plots"
					:key="index"
					xl="3"
					lg="4"
					md="6"
					sm="12"
					xs="12"
				>
					<plot-card
						:index="index"
						:numberOfPlots="numberOfDisplayedPlots"
						:name="plotsData[index].name"
						:plot="plotsData[index]"
						:plotType="plotsData[index].type"
						:activePlot="activePlot"
						@update:activePlot="activePlot = $event"
						:minimized="plotsData[index].minimized"
						@update:minimized="plotsData[index].minimized = $event"
					/>
				</v-col>
			</v-row>
			<v-row class="text-center d-flex align-center justify-space-around">
				<v-btn color="accent" @click="displayMorePlots"
					>Display More Plots</v-btn
				>
				<v-btn color="accent" @click="displayLessPlots"
					>Display Less Plots</v-btn
				>
			</v-row>
		</v-container>

		<plot-edit-view
			v-if="activePlot != null"
			:activePlot="activePlot"
			@update:activePlot="activePlot = $event"
			:plotType="activePlot.type"
		/>
	</div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import ComputePlotForm from "../components/ComputePlotForm.vue";
import PlotCard from "../components/PlotCard.vue";
import PlotEditView from "../components/PlotEditView.vue";
import { Plot } from "../data/Plot";
import { PlotType } from "../components/PlotType";

/**
 * Main component of the plots' layout for the Web UI.
 */
@Component({
	name: "PlotsLayout",
	components: {
		ComputePlotForm,
		PlotCard,
		PlotEditView,
	},
})
export default class PlotsLayout extends Vue {
	private plotsData: Plot[] = [];
	private activePlot: Plot | null = null;
	private numberOfDisplayedPlots = 6;
	private defaultNumberOfPlots = 6;

	/**
	 * Getter for the plots' data.
	 */
	get plots(): Plot[] {
		return this.plotsData;
	}
	/**
	 * Returns true if there is no plots' data available.
	 */
	get isPlotsDataEmpty(): boolean {
		return this.plotsData != null && this.plotsData.length != 0
			? false
			: true;
	}
	/**
	 * Getter of the number of plots, which should be displayed on the Web UI.
	 */
	get numberOfPlots(): number {
		return this.numberOfDisplayedPlots;
	}

	/**
	 * Increase the number of shown plots on the Web UI.
	 */
	displayMorePlots(): void {
		this.numberOfDisplayedPlots += this.defaultNumberOfPlots;

		if (this.numberOfPlots > this.plots.length) {
			this.numberOfDisplayedPlots = this.plots.length;
		}
	}
	/**
	 * Decrease the number of shown plots on the Web UI.
	 */
	displayLessPlots(): void {
		if (this.numberOfPlots % this.defaultNumberOfPlots != 0) {
			this.numberOfDisplayedPlots -=
				this.numberOfPlots % this.defaultNumberOfPlots;
		} else {
			this.numberOfDisplayedPlots -= this.defaultNumberOfPlots;
		}

		if (this.numberOfPlots < this.defaultNumberOfPlots) {
			this.numberOfDisplayedPlots = this.defaultNumberOfPlots;
		}
	}

	/**
	 * Add more examples of plots to the Web UI.
	 */
	addMoreExamplePlots(): void {
		this.plotsData.push({
			name: "Test: " + this.plotsData.length,
			type: PlotType.LINE_CHART,
			minimized: false,
			columnSize: 4,
		});
		this.numberOfDisplayedPlots = this.plotsData.length;
	}
	/**
	 * Add example data to the plots array.
	 */
	addPlotsExampleData(): void {
		this.plotsData.push({
			name: "language recognition",
			type: PlotType.LINE_CHART,
			minimized: false,
			columnSize: 4,
		});
		this.plotsData.push({
			name: "place recognition",
			type: PlotType.LINE_CHART,
			minimized: false,
			columnSize: 4,
		});
		this.plotsData.push({
			name: "gesture recognition",
			type: PlotType.LINE_CHART,
			minimized: false,
			columnSize: 4,
		});
		this.plotsData.push({
			name: "digit classification",
			type: PlotType.LINE_CHART,
			minimized: false,
			columnSize: 4,
		});
		this.plotsData.push({
			name: "DNA sequencing",
			type: PlotType.LINE_CHART,
			minimized: false,
			columnSize: 4,
		});
		this.plotsData.push({
			name: "MulTa-HDC",
			type: PlotType.LINE_CHART,
			minimized: false,
			columnSize: 4,
		});
		this.plotsData.push({
			name: "image recognition with MANN",
			type: PlotType.LINE_CHART,
			minimized: false,
			columnSize: 4,
		});
	}
	/**
	 * Vue: Run code after an instance is created.
	 * (Loading the example data into the array before rendering the page.)
	 */
	created(): void {
		this.addPlotsExampleData();
	}
}
</script>
<style>
.overlay,
.overlay-background {
	position: fixed;
	width: 100%;
	height: calc(100vh - 64px);
	top: 64px;
	left: 0;
}
.overlay {
	display: flex;
}
.overlay-content {
	display: flex;
	flex-grow: 1;
	justify-content: center;
	align-items: center;
}
.overlay-background {
	background-color: rgba(0, 0, 0, 0.5);
}
</style>