<template>
  <v-container>
    <plots-layout/>
  </v-container>
</template>

<script lang="ts">
  import Vue from "vue";
  import { Component } from "vue-property-decorator";
  import PlotsLayout from "../components/PlotsLayout.vue";

  /**
   * Simnple home view with a example chart
   */
  @Component({
    name: "Home",
    components: {
      PlotsLayout,
    }
  })
  export default class Home extends Vue {
  
  }
</script>
