<template>
  <div>
    <v-form>
      <v-container fluid>
        <v-card class="pa-md-4 mx-auto">
          <v-row>
            <v-col cols="12" md="4">
              <v-autocomplete
                v-model="value"
                :items="plotTypes"
                dense
                filled
                label="Type of Plot"
                color="blue"
                item-color="blue"
              >
              </v-autocomplete>

              <v-autocomplete
                v-model="value"
                :items="xAxisMetrics"
                dense
                filled
                label="x-Axis Metric"
                color="blue"
                item-color="blue"
              >
              </v-autocomplete>

              <v-autocomplete
                v-model="value"
                :items="yAxisMetrics"
                dense
                filled
                label="y-Axis Metric"
                color="blue"
                item-color="blue"
              >
              </v-autocomplete>
            </v-col>
          </v-row>
          <v-row>
            <v-col>
              <v-btn color="blue white--text" @click="addMoreExamplePlots"
                >Compute</v-btn
              >
            </v-col>
          </v-row>
        </v-card>
      </v-container>
    </v-form>

    <v-container fluid>
      <v-row>
        <v-col
          v-for="(plot, index) in plots"
          :key="plot.id"
          :cols="plot.columnSize"
        >
          <v-card
            class="pa-md-4 mx-auto"
            @click="activatePlot(plot)"
            v-if="index < numberOfPlots"
          >
            <v-card-title>
              <span>{{ plot.name }}</span>
              <v-spacer></v-spacer>
            </v-card-title>
            <simple-line-chart />
          </v-card>
        </v-col>
      </v-row>
      <v-row align-content="center">
        <v-col cols="4"></v-col>
        <v-col cols="2">
          <v-card class="d-flex justify-center mb-6" flat>
            <v-btn color="blue white--text" @click="displayMorePlots"
              >Display More Plots</v-btn
            >
          </v-card>
        </v-col>
        <v-col cols="2">
          <v-card class="d-flex justify-center mb-6" flat>
            <v-btn color="blue white--text" @click="displayLessPlots"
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
      <v-navigation-drawer hide-overlay stateless :value="activePlot != null">
        <v-btn>TEST</v-btn>
      </v-navigation-drawer>
      <v-fade-transition>
        <div class="overlay-content" v-show="activePlot != null">
          <v-card style="width: 75%" v-if="activePlot != null" @click.stop>
            <v-card-title class="text-h5 blue white--text">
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
/**
 * Interface with data, current status and column size of the plots.
 */
interface Plot {
  name: string;
  columnSize: number;
  //data:...
}
/**
 * Main component of the plots' layout for the Web UI.
 */
@Component({
  name: "PlotsLayout",
  components: {
    SimpleLineChart,
  },
})
export default class PlotsLayout extends Vue {
  private plotsData: Plot[] = [];
  private activePlot: Plot | null = null;
  private numberOfDisplayedPlots = 6;
  private defaultNumberOfPlots = 6;
  private value = null;
  /**
   * *******************
   * Methods for the plot form.
   * *******************
   */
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
  /**
   * *******************
   * Methods for editing the generated plots.
   * *******************
   */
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
    return this.plotsData != null && this.plotsData.length != 0 ? false : true;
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
    this.numberOfDisplayedPlots -= this.defaultNumberOfPlots;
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
      columnSize: 4,
    });
    this.numberOfDisplayedPlots++;
  }
  /**
   * Add example data to the plots array.
   */
  addPlotsExampleData(): void {
    this.plotsData.push({
      name: "language recognition",
      columnSize: 4,
    });
    this.plotsData.push({
      name: "place recognition",
      columnSize: 4,
    });
    this.plotsData.push({
      name: "gesture recognition",
      columnSize: 4,
    });
    this.plotsData.push({
      name: "digit classification",
      columnSize: 4,
    });
    this.plotsData.push({
      name: "DNA sequencing",
      columnSize: 4,
    });
    this.plotsData.push({
      name: "MulTa-HDC",
      columnSize: 4,
    });
    this.plotsData.push({
      name: "image recognition with MANN",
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
  position: absolute;
  width: 100%;
  height: 100%;
  top: 0;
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