<template>
    <v-container>
        <plots-layout />
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component } from "vue-property-decorator";
import PlotsLayout from "@/components/plot/PlotsLayout.vue";

@Component({
    name: "Plots",
    components: {
        PlotsLayout,
    },
})
export default class Plots extends Vue {}
</script>