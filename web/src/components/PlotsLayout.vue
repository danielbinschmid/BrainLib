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
                  <v-btn color="blue white--text">Compute</v-btn>
              </v-col>
          </v-row>
        </v-card>
      </v-container>
    </v-form>
    
    <v-container fluid>
      <v-row>
        <v-col v-for="plot in plots" :key="plot.id" cols="4">
          <v-card>
            <v-btn v-on:click="activatePlot" color="blue" icon>
              <v-icon>{{ iconMDIActivePlot }}</v-icon>
            </v-btn>
            <simple-line-chart />
          <v-card-title v-text="plot.name">
          </v-card-title>
          </v-card>
        </v-col>
      </v-row>
    </v-container>
    <!--
    <v-container>
      <v-row>
        <v-col>
          <v-card :max-width="plotSize">
            <v-btn v-on:click="activatePlot" color="blue" icon>
              <v-icon>{{ iconMDIActivePlot }}</v-icon>
            </v-btn>
            <simple-line-chart />
          </v-card>
        </v-col>
      </v-row>
    </v-container>
    -->
  </div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import SimpleLineChart from "../components/SimpleLineChart.vue";

@Component({
  name: "PlotsLayout",
  components: {
    SimpleLineChart,
  },
})
export default class PlotsLayout extends Vue {
  isPlotActive = false;

  get plotTypes(): string[] {
    return ["Line Chart", "Bar-Chart", "Scatter", "Pie"];
  }

  get value(): null {
    return null;
  }

  get xAxisMetrics(): string[]{
      return ["Dimension", "Training Size", "n"];
  }

  get yAxisMetrics(): string[]{
      return ["Accuracy", "Similarity", "Probability (%)"];
  }

  get plotSize(): number {
    return this.isPlotActive ? 1000 : 500;
  }

  get iconMDIActivePlot(): string {
    return this.isPlotActive ? "mdi-arrow-collapse" : "mdi-arrow-expand";
  }

  get plots(){
    return [
      {id: 1, name: "language recognition"},
      {id: 2, name: "place recognition"},
      {id: 3, name: "gesture recognition"},
      {id: 4, name: "digit classification"},
      {id: 5, name: "DNA sequencing"},
      {id: 6, name: "MulTa-HDC"},
      {id: 7, name: "image recognition with MANN"}
    ]
  }

  activatePlot(): void {
    this.isPlotActive = !this.isPlotActive;
  }
}
</script>