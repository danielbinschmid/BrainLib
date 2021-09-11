<template>
    <v-container>
        <executions-layout />
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component } from "vue-property-decorator";
import ExecutionsLayout from "../components/pipeline-executions/ExecutionsLayout.vue"

@Component({
    name: "Executions",
    components: {
        ExecutionsLayout,
    },
})
export default class Executions extends Vue {}
</script>