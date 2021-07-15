<template>
  <div>
    <canvas ref="linechart"/>
  </div>
</template>
<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import { Prop } from "vue-property-decorator";
import { Execution } from "../data/Execution"
import { ChartOptions } from "chart.js";
import Chart from "chart.js/auto"

@Component({
  name: "ExecutionChart"
})
export default class ExecutionChart extends Vue {

  @Prop()
  execution!: {
    datas: Record<string, [number, number][]>
  }

  private get chartData() {
    const labels = new Set<number>();
    for (const data of Object.values(this.execution.datas)) {
      for (const [x, y] of data) {
        labels.add(x);
      }
    }
    return {
        labels: [...labels].sort((a, b) => a - b),
        datasets: Object.entries(this.execution.datas).map(([label, points]) => {
          return {
            label: label,
            fill: false,
            borderColor: this.$vuetify.theme.currentTheme.accent?.toString(),
            data: points.map(([x, y]) => ({
              x: x,
              y: y
            }))
          }
        })
      };
  }

  private get chartOptions(): ChartOptions {
    return {
      responsive: true
    };
  }

  mounted() {
    console.log(this.chartData);
    const linechart = this.$refs.linechart;
    console.log(linechart);
    new Chart(linechart as HTMLCanvasElement, {
      type: "line",
      options: this.chartOptions,
      data: this.chartData
    });
  }
}
</script>
