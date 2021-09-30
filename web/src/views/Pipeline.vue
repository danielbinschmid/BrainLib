<template>
    <div v-if="pipeline">
        <page-title 
            class="mx-5 mt-3 mb-1"
            :title="pipeline.id"
            backButton
            @back="onBack"
        >
            <v-tooltip bottom>
                <template v-slot:activator="{ on, attrs }">
                    <v-btn
                        icon
                        class="ml-2 mr-4"
                        v-bind="attrs"
                        v-on="on"
                        @click="updatePipelineDialog = true"
                    >
                        <v-icon>
                            mdi-pencil
                        </v-icon>
                    </v-btn>
                </template>
                <span>Edit id &amp; description</span>
            </v-tooltip>
            <v-card 
                :elevation="validationResult.validationResult ? 0 : undefined" 
                class="error-card"
            >
                <v-tooltip bottom>
                    <template v-slot:activator="{ on, attrs }">
                        <v-btn
                            icon
                            class="mr-2 ml-1"
                            :color="validationResult.validationResult ? undefined : 'error'"
                            @click="onValidateClick()"
                            v-bind="attrs"
                            v-on="on"
                        >
                            <v-icon>
                                {{ validationResult.validationResult ? "mdi-reload" : "mdi-reload-alert" }}
                            </v-icon>
                        </v-btn>
                    </template>
                    <span>Validate</span>
                </v-tooltip>
                <label class="mr-3 text-body error-message-label">
                    {{ errorMessage }}
                </label>
            </v-card>
            <div style="flex-grow: 1;"/>
            <v-tooltip bottom>
                <template v-slot:activator="{ on, attrs }">
                    <v-btn
                        icon
                        @click="onLayoutClick()"
                        v-bind="attrs"
                        v-on="on"
                    >
                        <v-icon>
                            mdi-merge
                        </v-icon>
                    </v-btn>
                </template>
                <span>Layout graph</span>
            </v-tooltip>
            <v-tooltip bottom>
                <template v-slot:activator="{ on, attrs }">
                    <v-btn
                        icon
                        @click="onSaveClick()"
                        v-bind="attrs"
                        v-on="on"
                    >
                        <v-icon>
                            mdi-content-save
                        </v-icon>
                    </v-btn>
                </template>
                <span>Save</span>
            </v-tooltip>
        </page-title>
        <div class="pipeline-designer">
            <pipeline-designer
                ref="pipelineDesigner"
                :schemas="schemas"
                :pipelineValidationError="validationError"
            />
        </div>
        <add-pipeline-dialog 
            :value="updatePipelineDialog"
            :currentMetaPipelineSummary="pipeline"
            @accept="onUpdatePipeline"
            @cancel="updatePipelineDialog = false"
        />
        <v-dialog 
            v-model="pendingChangesDialog"
            max-width="350px"
        >
            <v-card>
                <v-card-title>
                    Unsaved changes
                </v-card-title>
                <v-card-text>
                    There are unsaved changes
                </v-card-text>
                <v-card-actions>
                    <v-spacer/>
                    <v-btn
                        text
                        @click="pendingChangesDialog = false"
                    >
                        Cancel
                    </v-btn>
                    <v-btn
                        text
                        color="error"
                        @click="navigateToPipelines()"
                    >
                        Discard
                    </v-btn>
                    <v-btn
                        text
                        color="primary"
                        @click="saveAndGoBack()"
                    >
                        Save
                    </v-btn>
                </v-card-actions>
            </v-card>
        </v-dialog>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Watch } from "vue-property-decorator";
import PipelineDesigner from "@/components/pipeline-designer/PipelineDesigner.vue";
import AddPipelineDialog from "@/components/pipeline/AddPipelineDialog.vue";
import PageTitle from "@/components/PageTitle.vue";
import * as api from "@/data/api";
import { deleteMetaPipeline, fixedEncodeURIComponent, getMetaPipeline, getNodeSchemas, updateMetaPipeline, validateMetaPipeline, validatePipelineById } from "@/api";
import { isEqual, cloneDeep } from "lodash";

@Component({
    name: "Pipeline",
    components: {
        PipelineDesigner,
        AddPipelineDialog,
        PageTitle
    },
})
export default class Pipeline extends Vue {
    /**
     * Typed refs
     */
    $refs!: {
        pipelineDesigner: PipelineDesigner
    }

    /**
     * List of all current NodeSchemas
     */
    private schemas: string[] = [];

    /**
     * Current loaded MetaPipeline
     */
    private pipeline: api.MetaPipeline | null = null;

    /**
     * Last saved version of the pipeline
     */
    private lastSavedPipeline: api.MetaPipeline | null = null;

    /**
     * Current pipeline validation result
     */
    private validationResult: api.PipelineValidationResult = {
        validationResult: true
    }

    /**
     * Controls the dialog used to update the name and description of the MetaPipeline
     */
    private updatePipelineDialog = false;

    /**
     * Controls the dialog used to inform the user about pending changes
     */
    private pendingChangesDialog = false;

    /**
     * Current pipeline validation error, null if not existing
     */
    private get validationError(): api.PipelineValidationError | null {
        return this.validationResult.pipelineValidationError ?? null;
    }

    /**
     * Current pipeline validation error message, empty if not existing
     */
    private get errorMessage(): string {
        return this.validationError?.message ?? "";
    }

    /**
     * Pipeline id from route
     */
    private get pipelineId(): string {
        return this.$route.params.id;
    }

    /**
     * Called on mount, loads the pipeline and reloads schemas
     */
    async mounted(): Promise<void> {
        await this.reloadSchemas();
        await this.loadMetaPipeline();
    }

    /**
     * Can be called to reload all NodeSchemas
     */
    private async reloadSchemas(): Promise<void> {
        this.schemas = await getNodeSchemas() ?? [];
    }

    /**
     * Loads the MetaPipeline
     */
    private async loadMetaPipeline(): Promise<void> {
        const pipeline = await getMetaPipeline(this.pipelineId);
        if (pipeline != undefined) {
            this.pipeline = pipeline;
            this.lastSavedPipeline = cloneDeep(pipeline);
            await this.$nextTick();
            await this.$refs.pipelineDesigner.loadMetaPipeline(this.pipeline);
            const validationResult = await validatePipelineById(this.pipelineId);
            if (validationResult != undefined) {
                this.validationResult = validationResult;
            }
        }
    }

    /**
     * Validates the MetaPipeline
     */
    private async onValidateClick(): Promise<void> {
        const metaPipeline = this.$refs.pipelineDesigner.getMetaPipeline();
        if (metaPipeline != undefined) {
            const result = await validateMetaPipeline(metaPipeline);
            if (result != undefined) {
                this.validationResult = result;
            }
        }
    }

    /**
     * Saves the current MetaPipeline to the backend
     */
    private async onSaveClick(): Promise<void> {
        const metaPipeline = this.$refs.pipelineDesigner.getMetaPipeline();
        if (metaPipeline != undefined) {
            if (this.pipeline != undefined) {
                metaPipeline.id = this.pipeline.id;
                metaPipeline.description = this.pipeline.description;
            }
            await updateMetaPipeline(this.pipelineId, metaPipeline);
            this.lastSavedPipeline = cloneDeep(metaPipeline);
            this.onValidateClick();
            if (this.pipelineId != metaPipeline.id) {
                this.$router.replace(`/pipelines/${fixedEncodeURIComponent(metaPipeline.id)}`);
            }
        }
    }

    /**
     * Layouts the graph
     */
    private async onLayoutClick(): Promise<void> {
        this.$refs.pipelineDesigner.layoutGraph();
    }

    /**
     * Updates the id and description of this MetaPipeline
     * 
     * @param pipeline new id and description of the pipeline to update
     */
    private onUpdatePipeline(pipeline: { id: string, description: string }): void {
        if (this.pipeline != null) {
            this.pipeline.id = pipeline.id;
            this.pipeline.description = pipeline.description;
        }
        this.updatePipelineDialog = false;
    }

    /**
     * Called on click on back button
     */
    private onBack(): void {
        if (!this.$refs.pipelineDesigner.goBackIfPossible()) {
            if (isEqual(this.lastSavedPipeline, this.$refs.pipelineDesigner.getMetaPipeline())) {
                this.navigateToPipelines();
            } else {
                this.pendingChangesDialog = true;
            }
        }
    }

    /**
     * Saves and goes back
     */
    private async saveAndGoBack(): Promise<void> {
        await this.onSaveClick();
        this.navigateToPipelines();
    }

    /**
     * Navigates to /pipelines
     */
    private navigateToPipelines(): void {
        this.$router.push("/pipelines");
    }

    /**
     * Watches the route, and updates the id of this.pipeline on change
     */
    @Watch("$route", { deep: true })
    private async onRouteChanged(): Promise<void> {
        if (this.pipeline?.id != this.pipelineId) {
            await this.loadMetaPipeline();
        }
    }
}
</script>
<style scoped>
.pipeline-designer {
    width: 100%;
    height: calc(100vh - 64px - 56px);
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