<template>
  <v-container>
    <v-card v-for="(execution, idx) in executions" :key="idx">
      <execution-chart :execution="execution"/>
    </v-card>
  </v-container>
</template>

<script lang="ts">
  import { Execution } from "@/data/Execution";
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
    executions: Execution[] = []

    private async updateExecutions(): Promise<void> {
      const res = await axios.get("/api/execution");
      this.executions = res.data.executions;
    }

    mounted(): void {
      this.updateExecutions();
    }
  }
</script>
