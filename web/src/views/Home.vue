<template>
  <v-container>
    <v-card v-for="(execution, idx) in executions" :key="idx">
      <execution-chart :execution="execution"/>
    </v-card>
  </v-container>
</template>

<script lang="ts">
  import Vue from "vue";
  import { Component } from "vue-property-decorator";
  import ExecutionChart from "../components/ExecutionChart.vue";
  import axios from "axios";

  @Component({
    name: "Home",
    components: {
      ExecutionChart
    }
  })
  export default class Home extends Vue {

    private async updateExecutions(): Promise<void> {
    }

    mounted(): void {
      this.updateExecutions();
    }
  }
</script>
