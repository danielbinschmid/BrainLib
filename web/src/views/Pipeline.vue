<template>
    <div v-if="pipeline">
        <div class="titlebar">
            <label class="pipeline-id-label text-h6 ml-3">
                {{ pipeline.id }}
            </label>
            <v-btn 
                icon
                class="ml-2 mr-4"
            >
                <v-icon>
                    mdi-pencil
                </v-icon>
            </v-btn>
            <v-card 
                :elevation="validationResult.validationResult ? 0 : undefined" 
                class="error-card"
            >
                <v-btn 
                    icon
                    class="mr-2 ml-1"
                    :color="validationResult.validationResult ? undefined : 'error'"
                    @click="onValidateClick()"
                >
                    <v-icon>
                        {{ validationResult.validationResult ? "mdi-reload" : "mdi-reload-alert" }}
                    </v-icon>
                </v-btn>
                <label class="mr-3 text-body error-message-label">
                    {{ errorMessage }}
                </label>
            </v-card>
            <div style="flex-grow: 1;"/>
            <v-btn 
                icon
                @click="onSaveClick()"
            >
                <v-icon>
                    mdi-content-save
                </v-icon>
            </v-btn>
            <v-btn 
                icon
                color="error"
                class="mr-3"
                @click="onDeleteClick()"
            >
                <v-icon>
                    mdi-delete
                </v-icon>
            </v-btn>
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
import { Component, Watch } from "vue-property-decorator";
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

    private schemas: string[] = [];

    private pipeline: api.MetaPipeline | null = null;

    private validationResult: api.PipelineValidationResult = {
        validationResult: true
    }

    private get validationError(): api.PipelineValidationError | null {
        return this.validationResult.pipelineValidationError ?? null;
    }

    private get errorMessage(): string {
        return this.validationError?.message ?? "";
    }

    private get pipelineId(): string {
        return this.$route.params.id;
    }

    async mounted(): Promise<void> {
        await this.reloadSchemas();
        await this.loadMetaPipeline();
    }

    private async reloadSchemas(): Promise<void> {
        this.schemas = (await axios.get("/api/node-schemas")).data.array;
    }

    private async loadMetaPipeline(): Promise<void> {
        try {
            const result = await axios.get(`/api/meta-pipelines/${this.pipelineId}`);
            this.pipeline = result.data as api.MetaPipeline;
            await this.$nextTick();
            await this.$refs.pipelineDesigner.loadMetaPipeline(this.pipeline); // TODO support unloading pipeline
        } catch(e) {
            console.log(e)
            // TODO global error handling
        }
    }

    private async onValidateClick(): Promise<void> {
        const metaPipeline = this.$refs.pipelineDesigner.getMetaPipeline();
        if (metaPipeline != undefined) {
            try {
                const result = await axios.post("/api/validation", metaPipeline);
                this.validationResult = result.data as api.PipelineValidationResult;
            } catch {
                // TODO global error handling
            }
        }
    }

    private async onSaveClick(): Promise<void> {
        const metaPipeline = this.$refs.pipelineDesigner.getMetaPipeline();
        if (metaPipeline != undefined) {
            if (this.pipeline != undefined) {
                metaPipeline.id = this.pipeline.id;
                metaPipeline.description = this.pipeline.description;
            }
            try {
                await axios.put(`/api/meta-pipelines/${this.pipelineId}`, metaPipeline);
                if (this.pipelineId != metaPipeline.id) {
                    this.$router.push(`/pipelines/${metaPipeline.id}`);
                }
            } catch {
                // TODO global error handling
            }
        }
    }

    private async onDeleteClick(): Promise<void> {
        try {
            await axios.delete(`/api/meta-pipelines/${this.pipelineId}`);
        } catch {
            // TODO global error handling
        }
    }

    @Watch("$route", { deep: true })
    private async onRouteChanged(): Promise<void> {
        if (this.pipeline?.id != this.pipelineId) {
            await this.loadMetaPipeline();
        }
    }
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
.pipeline-id-label {
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 40%;
    flex-shrink: 0;
}
.error-message-label {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}
.error-card {
    display: flex;
    align-items: center;
    min-width: 0px;
    min-width: 40px;
}
</style>