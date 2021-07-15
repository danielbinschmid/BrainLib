<template>
  <div>
    <canvas ref="linechart"/>
  </div>
</template>

<script lang="ts">
  import Vue from "vue";
  import Component from "vue-class-component";
  import { ChartOptions } from "chart.js";
  import Chart from "chart.js/auto"

  /**
   * Simple line chart example using chart.js
   */
  @Component({
    name: "SimpleLineChart"
  })
  export default class SimpleLineChart extends Vue {

    /**
     * Getter for some example chart data
     */
    private get chartData() {
      return {
          labels: [0, 1, 2, 5, 7, 9],
          datasets: [
            {
              label: "Line 1",
              fill: false,
              borderColor: this.$vuetify.theme.currentTheme.accent?.toString(),
              data: [
                { x: 0, y: 0 },
                { x: 1, y: 4 },
                { x: 2, y: 2 },
                { x: 5, y: -1 },
                { x: 9, y: 10 }
              ]
            },
            {
              label: "Line 2",
              fill: false,
              borderColor: this.$vuetify.theme.currentTheme.accent?.toString(),
              data: [
                { x: 0, y: -2 },
                { x: 9, y: 4 },
              ]
            }
          ]
        };
    }

    /**
     * Getter for the chartoptions
     */
    private get chartOptions(): ChartOptions {
      return {
        responsive: true
      };
    }

    /**
     * Called after mount, renders the chart
     */
    mounted(): void {
      const linechart = this.$refs.linechart;
      new Chart(linechart as HTMLCanvasElement, {
        type: "line",
        options: this.chartOptions,
        data: this.chartData
      });
    }
  }
</script>
