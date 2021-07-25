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
        <v-col v-for="plot in plots" :key="plot.id" :cols="plot.columnSize">
          <v-card class="pa-md-4 mx-auto">
            <v-card-title class="text-h5 blue white--text">
              {{plot.name}}
            </v-card-title>

            <simple-line-chart />
  
            <v-dialog v-model="dialog" width="500">
              <template v-slot:activator="{ on, attrs }">
                <v-btn color="blue white--text" v-bind="attrs" v-on="on" @click="activatePlot(plot.id)">
                  Edit
                </v-btn>
              </template>
            </v-dialog>
          </v-card>
        </v-col>
      </v-row>

      <v-dialog v-model="dialog" width="1250">
        <v-card>
          <v-card-title class="text-h5 blue white--text">
            {{activePlotName}}
          </v-card-title>

          <simple-line-chart />

          <v-divider></v-divider>

          <v-card-actions>
            <v-spacer></v-spacer>
            <v-btn color="blue white--text" text @click="deactivatePlot">
              I accept
            </v-btn>
          </v-card-actions>
        </v-card>
      </v-dialog>
    </v-container>
  </div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import SimpleLineChart from "../components/SimpleLineChart.vue";

interface Plot {
  id: number;
  name: string;
  isActivated: boolean;
  columnSize: number;
}

@Component({
  name: "PlotsLayout",
  components: {
    SimpleLineChart,
  },
})
export default class PlotsLayout extends Vue {
  private plotsData: Plot[] = [];
  private dialog: any = false;
  
  get plotTypes(): string[] {
    return ["Line Chart", "Bar-Chart", "Scatter", "Pie"];
  }

  get value(): null {
    return null;
  }

  get xAxisMetrics(): string[] {
    return ["Dimension", "Training Size", "n"];
  }

  get yAxisMetrics(): string[] {
    return ["Accuracy", "Similarity", "Probability (%)"];
  }

  get plots(): Plot[] {
    return this.plotsData;
  }

  get isPlotsDataEmpty():boolean {
    return (this.plotsData != null && this.plotsData.length != 0) ? false : true;
  }

  get noActivePlots(): boolean {
    if(!this.isPlotsDataEmpty){
      for (let pl of this.plotsData) {
        if (pl.isActivated == true) {
          return false;
        }
      }
    }
    return true;
  }

  get activePlot(): any {
    if(!this.isPlotsDataEmpty){
      for (let pl of this.plotsData) {
        if (pl.isActivated == true) {
          return pl;
        }
      }
    }
    return null;
  }

  get activePlotName(): string{
    return (this.activePlot != null) ? this.activePlot.name : "No Plot Name";
  }

  indexOfPlot(id:number): any{
    if(!this.isPlotsDataEmpty){
      for(let pl of this.plotsData){
        if(pl.id == id){
          return this.plotsData.indexOf(pl);
        }
      }
    }

    return null;
  }

  activatePlot(id:number): void {
    if(this.noActivePlots){
      if(this.indexOfPlot(id) != null){
        this.plotsData[this.indexOfPlot(id)].isActivated = true;
      }
    } else {
      if(this.indexOfPlot(id) != null){
        if(this.plotsData[this.indexOfPlot(id)].isActivated != true) {
          for(let pl of this.plotsData){
            pl.isActivated = false;
          }

          this.plotsData[this.indexOfPlot(id)].isActivated = true;
        }
      }
    }
  }

  deactivatePlot(): void{
    this.dialog = false;
    if(this.activePlot != null){
      this.activePlot.isActivated = false;
    }
  }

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

  created(): void {
    this.addPlotsExampleData();
  }
}
</script>