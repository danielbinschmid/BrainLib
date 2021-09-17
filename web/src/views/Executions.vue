<template>
    <div class="mx-5 mt-3">
        <executions-layout />
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component } from "vue-property-decorator";
import ExecutionsLayout from "../components/pipeline-executions/ExecutionsLayout.vue";

@Component({
    name: "Executions",
    components: {
        ExecutionsLayout,
    },
})
export default class Executions extends Vue {}
</script>