<template>
    <v-container>
        <pipelines-layout />
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component } from "vue-property-decorator";
import PipelinesLayout from "../components/PipelinesLayout.vue";

@Component({
    name: "Pipelines",
    components: {
        PipelinesLayout,
    },
})
export default class Pipelines extends Vue {}
</script>
