<template>
    <div>
        <div class="titlebar">
        </div>
        <div class="pipeline-designer">
            <pipeline-designer
                ref="pipelineDesigner"
                :schemas="schemas"
                :pipelineValidationError="validationError"
            />
        </div>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component } from "vue-property-decorator";
import PipelineDesigner from "@/components/pipeline-designer/PipelineDesigner.vue";
import axios from "axios";
import * as api from "@/data/api";

@Component({
    name: "Pipeline",
    components: {
        PipelineDesigner
    },
})
export default class Pipeline extends Vue {
    $refs!: {
        pipelineDesigner: PipelineDesigner
    }

    private validationError: api.PipelineValidationError | null = null;

    async created(): Promise<void> {
        await this.reloadSchemas();
    }

    private async reloadSchemas(): Promise<void> {
        this.schemas = (await axios.get("/api/node-schemas")).data.array;
    }

    private schemas: string[] = []
}
</script>
<style scoped>
.titlebar {
    height: 50px;
    display:flex;
    align-items:center;
    padding-left: 10px;
}
.pipeline-designer {
    width: 100%;
    height: calc(100vh - 64px - 50px);
}
</style>