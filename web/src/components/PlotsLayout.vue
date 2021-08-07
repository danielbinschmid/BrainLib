<template>
	<div>
		<v-container fluid>
			<v-card class="pa-md-4 mx-auto">
				<compute-plot-form />
				<v-row>
					<v-col>
						<v-btn color="accent" @click="addMoreExamplePlots"
							>Compute</v-btn
						>
					</v-col>
				</v-row>
			</v-card>
		</v-container>

		<v-container fluid>
			<v-row>
				<v-col
					class="shrink"
					v-for="(plot, index) in plots"
					:key="index"
					:cols="plot.columnSize"
				>
					<v-expand-transition>
						<v-card
							class="pa-md-4 mx-auto"
							v-if="index < numberOfPlots"
						>
							<v-card-title>
								<span>{{ plot.name }}</span>
								<v-spacer></v-spacer>
								<v-btn
									icon
									color="accent"
									@click="plot.minimized = !plot.minimized"
								>
									<v-icon v-if="!plot.minimized"
										>mdi-window-minimize</v-icon
									>
									<v-icon v-else>mdi-window-maximize</v-icon>
								</v-btn>
							</v-card-title>
							<div
								v-show="!plot.minimized"
								@click="activatePlot(plot)"
							>
								<simple-line-chart />
							</div>
						</v-card>
					</v-expand-transition>
				</v-col>
			</v-row>
			<v-row align-content="center">
				<v-col cols="4"></v-col>
				<v-col cols="2">
					<v-card class="d-flex justify-center mb-6" flat>
						<v-btn color="accent" @click="displayMorePlots"
							>Display More Plots</v-btn
						>
					</v-card>
				</v-col>
				<v-col cols="2">
					<v-card class="d-flex justify-center mb-6" flat>
						<v-btn color="accent" @click="displayLessPlots"
							>Display Less Plots</v-btn
						>
					</v-card>
				</v-col>
				<v-col cols="4"></v-col>
			</v-row>
		</v-container>

		<v-fade-transition>
			<div class="overlay-background" v-show="activePlot != null"></div>
		</v-fade-transition>
		<div
			class="overlay"
			:style="activePlot == null ? 'pointer-events: none' : ''"
		>
			<v-navigation-drawer
				hide-overlay
				stateless
				:value="activePlot != null"
			>
				<v-btn>TEST</v-btn>
			</v-navigation-drawer>
			<v-fade-transition>
				<div class="overlay-content">
					<v-card
						style="width: 75%"
						v-if="activePlot != null"
						@click.stop
					>
						<v-card-title class="text-h5 accent">
							<span>{{ activePlot.name }}</span>
							<v-spacer></v-spacer>
							<v-btn icon @click="deactivatePlot" color="white">
								<v-icon>mdi-close-outline</v-icon>
							</v-btn>
						</v-card-title>

						<simple-line-chart />
					</v-card>
				</div>
			</v-fade-transition>
		</div>
	</div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import SimpleLineChart from "../components/SimpleLineChart.vue";
import ComputePlotForm from "../components/ComputePlotForm.vue";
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
	 * Deactivates the previous activated plots and set the selected to the current active plot.
	 */
	activatePlot(plot: Plot): void {
		this.activePlot = plot;
	}
	/**
	 * Change the status of a plot from active to not active and ends the dialog.
	 */
	deactivatePlot(): void {
		this.activePlot = null;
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