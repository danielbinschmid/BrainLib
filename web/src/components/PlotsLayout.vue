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
              <v-btn color="blue white--text" @click="addMoreExamplePlots">Compute</v-btn>
            </v-col>
          </v-row>
        </v-card>
      </v-container>
    </v-form>

    <v-container fluid>
      <v-dialog v-model="dialog">
        <template v-slot:activator="{ on, attrs }">
          <v-row>
            <v-col
              v-for="(plot, index) in plots"
              :key="plot.id"
              :cols="plot.columnSize"
            >
              <v-card
                class="pa-md-4 mx-auto"
                v-bind="attrs"
                v-on="on"
                @click="activatePlot(plot.id)"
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
                <v-btn color="blue white--text" @click="displayLessPlots">Display Less Plots</v-btn>
              </v-card>
            </v-col>
            <v-col cols="4"></v-col>
          </v-row>
        </template>
      </v-dialog>

      <v-dialog v-model="dialog" fullscreen transition="slide-x-transition">
        <v-row>
          <v-col cols="2">
            <v-card :height="windowHeight">
              <v-card-title>
                <span>{{ activePlotName }}</span>
                <v-spacer></v-spacer>
              </v-card-title>

              <v-divider></v-divider>
            </v-card>
          </v-col>

          <v-col cols="1"> </v-col>

          <v-col cols="8" align-self="center">
            <v-card>
              <v-card-title class="text-h5 blue white--text">
                <span>{{ activePlotName }}</span>
                <v-spacer></v-spacer>
                <v-btn icon @click="deactivatePlot" color="white">
                  <v-icon>mdi-close-outline</v-icon>
                </v-btn>
              </v-card-title>

              <simple-line-chart />
            </v-card>
          </v-col>

          <v-col cols="1"> </v-col>
        </v-row>
      </v-dialog>
    </v-container>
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
  id: number;
  name: string;
  isActivated: boolean;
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
  private numberOfDisplayedPlots = 6;
  private defaultNumberOfPlots = 6;

  private value = null;
  private dialog = false;
  private windowHeight = window.innerHeight;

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
   * Returns true if there are no plots active at the moment.
   */
  get noActivePlots(): boolean {
    if (!this.isPlotsDataEmpty) {
      for (let pl of this.plotsData) {
        if (pl.isActivated == true) {
          return false;
        }
      }
    }
    return true;
  }

  /**
   * Returns the current active plot.
   */
  get activePlot(): any {
    if (!this.isPlotsDataEmpty) {
      for (let pl of this.plotsData) {
        if (pl.isActivated == true) {
          return pl;
        }
      }
    }
    return null;
  }

  /**
   * Returns the name of the current active plot.
   */
  get activePlotName(): string {
    return this.activePlot != null ? this.activePlot.name : "No Plot Name";
  }

  /**
   * Getter of the number of plots, which should be displayed on the Web UI.
   */
  get numberOfPlots(): number {
    return this.numberOfDisplayedPlots;
  }

  /**
   * Returns the index of the plot.
   */
  indexOfPlot(id: number): any {
    if (!this.isPlotsDataEmpty) {
      for (let pl of this.plotsData) {
        if (pl.id == id) {
          return this.plotsData.indexOf(pl);
        }
      }
    }

    return null;
  }

  /**
   * Deactivates the previous activated plots and set the selected to the current active plot.
   */
  activatePlot(id: number): void {
    if (this.noActivePlots) {
      if (this.indexOfPlot(id) != null) {
        this.plotsData[this.indexOfPlot(id)].isActivated = true;
      }
    } else {
      if (this.indexOfPlot(id) != null) {
        if (this.plotsData[this.indexOfPlot(id)].isActivated != true) {
          for (let pl of this.plotsData) {
            pl.isActivated = false;
          }

          this.plotsData[this.indexOfPlot(id)].isActivated = true;
        }
      }
    }
  }

  /**
   * Change the status of a plot from active to not active and ends the dialog.
   */
  deactivatePlot(): void {
    this.dialog = false;
    if (this.activePlot != null) {
      this.activePlot.isActivated = false;
    }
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

    if(this.numberOfPlots < this.defaultNumberOfPlots){
      this.numberOfDisplayedPlots = this.defaultNumberOfPlots;
    }
  }

  /**
   * Add more examples of plots to the Web UI.
   */
  addMoreExamplePlots(): void{
    this.plotsData.push({
      id: this.plotsData.length,
      name: "Test: " + this.plotsData.length,
      isActivated: false,
      columnSize: 4,
    });
    this.numberOfDisplayedPlots++;
  }

  /**
   * Add example data to the plots array.
   */
  addPlotsExampleData(): void {
    this.plotsData.push({
      id: 0,
      name: "language recognition",
      isActivated: false,
      columnSize: 4,
    });
    this.plotsData.push({
      id: 1,
      name: "place recognition",
      isActivated: false,
      columnSize: 4,
    });
    this.plotsData.push({
      id: 2,
      name: "gesture recognition",
      isActivated: false,
      columnSize: 4,
    });
    this.plotsData.push({
      id: 3,
      name: "digit classification",
      isActivated: false,
      columnSize: 4,
    });
    this.plotsData.push({
      id: 4,
      name: "DNA sequencing",
      isActivated: false,
      columnSize: 4,
    });
    this.plotsData.push({
      id: 5,
      name: "MulTa-HDC",
      isActivated: false,
      columnSize: 4,
    });
    this.plotsData.push({
      id: 6,
      name: "image recognition with MANN",
      isActivated: false,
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