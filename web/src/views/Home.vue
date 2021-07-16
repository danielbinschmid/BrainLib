<template>
  <v-container>
    <v-card>
      <simple-line-chart/>
    </v-card>
  </v-container>
</template>

<script lang="ts">
  import Vue from "vue";
  import { Component } from "vue-property-decorator";
  import SimpleLineChart from "../components/SimpleLineChart.vue";

  /**
   * Simnple home view with a example chart
   */
  @Component({
    name: "Home",
    components: {
      SimpleLineChart
    }
  })
  export default class Home extends Vue {

  }
</script>
