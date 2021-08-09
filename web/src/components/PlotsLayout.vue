<template>
	<div>
		<compute-plot-form :compute="addMoreExamplePlots" />

		<v-container fluid>
			<v-row>
				<v-col
					class="shrink"
					v-for="(plot, index) in plots"
					:key="index"
					:cols="plot.columnSize"
				>
					<plot-card
						:index="index"
						:numberOfPlots="numberOfDisplayedPlots"
						:name="plotsData[index].name"
						:plot="plotsData[index]"
						:activePlot="activePlot"
						@update:activePlot="activePlot = $event"
						:minimized="plotsData[index].minimized"
						@update:minimized="plotsData[index].minimized = $event"
					/>
				</v-col>
			</v-row>

			<number-of-plots-buttons
				:numberOfDisplayedPlots="numberOfDisplayedPlots"
				@update:numberOfDisplayedPlots="numberOfDisplayedPlots = $event"
				:defaultNumberOfPlots="defaultNumberOfPlots"
				:maxNumberOfPlots="plotsData.length"
			/>
		</v-container>

		<plot-edit-view
			v-if="activePlot != null"
			:activePlot="activePlot"
			@update:activePlot="activePlot = $event"
			:name="activePlot.name"
		/>
	</div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import SimpleLineChart from "../components/SimpleLineChart.vue";
import ComputePlotForm from "../components/ComputePlotForm.vue";
import PlotCard from "../components/PlotCard.vue";
import PlotEditView from "../components/PlotEditView.vue";
import NumberOfPlotsButtons from "../components/NumberOfPlotsButtons.vue";
/**
 * Interface with data, current status and column size of the plots.
 */
interface Plot {
	name: string;
	columnSize: number;
	minimized: boolean;
	//data:...
}
/**
 * Main component of the plots' layout for the Web UI.
 */
@Component({
	name: "PlotsLayout",
	components: {
		SimpleLineChart,
		ComputePlotForm,
		PlotCard,
		PlotEditView,
		NumberOfPlotsButtons,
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
	 * Add more examples of plots to the Web UI.
	 */
	addMoreExamplePlots(): void {
		this.plotsData.push({
			name: "Test: " + this.plotsData.length,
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
			minimized: false,
			columnSize: 4,
		});
		this.plotsData.push({
			name: "place recognition",
			minimized: false,
			columnSize: 4,
		});
		this.plotsData.push({
			name: "gesture recognition",
			minimized: false,
			columnSize: 4,
		});
		this.plotsData.push({
			name: "digit classification",
			minimized: false,
			columnSize: 4,
		});
		this.plotsData.push({
			name: "DNA sequencing",
			minimized: false,
			columnSize: 4,
		});
		this.plotsData.push({
			name: "MulTa-HDC",
			minimized: false,
			columnSize: 4,
		});
		this.plotsData.push({
			name: "image recognition with MANN",
			minimized: false,
			columnSize: 4,
		});
	}
	/**
	 * Vue: Run code after an instance is created.
	 * (Lodaing the example data into the array before rendering the page.)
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