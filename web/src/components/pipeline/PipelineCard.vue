<template>
    <div>
        <v-expand-transition>
            <v-card
                :ripple="false"
                class="pa-md-4 mx-auto"
                @click.stop="pipeline.minimized = !pipeline.minimized"
            >
                <v-card-title>
                    <v-tooltip top>
                        <template v-slot:activator="{ on, attrs }">
                            <span
                                class="card-title-flex-box"
                                v-bind="attrs"
                                v-on="on"
                                >{{ pipeline.id }}</span
                            >
                        </template>
                        <span v-if="!pipeline.minimized">{{ "Minimize" }}</span>
                        <span v-if="pipeline.minimized">{{ "Maximize" }}</span>
                    </v-tooltip>
                    <v-tooltip top>
                        <template v-slot:activator="{ on, attrs }">
                            <span v-bind="attrs" v-on="on">
                                <v-btn icon color="accent">
                                    <v-icon v-show="!pipeline.minimized"
                                        >mdi-window-minimize</v-icon
                                    >
                                    <v-icon v-show="pipeline.minimized"
                                        >mdi-window-maximize</v-icon
                                    >
                                </v-btn>
                            </span>
                        </template>
                        <span v-if="!pipeline.minimized">{{ "Minimize" }}</span>
                        <span v-if="pipeline.minimized">{{ "Maximize" }}</span>
                    </v-tooltip>

                    <v-dialog v-model="deleteDialog" persistent max-width="290">
                        <template v-slot:activator="{ on: dialog, attrs }">
                            <v-tooltip top>
                                <template v-slot:activator="{ on: tooltip }">
                                    <v-btn
                                        icon
                                        color="accent"
                                        v-bind="attrs"
                                        v-on="{ ...tooltip, ...dialog }"
                                    >
                                        <v-icon>
                                            mdi-close-thick
                                        </v-icon>
                                    </v-btn>
                                </template>
                                <span> {{ "Delete " + pipeline.id }} </span>
                            </v-tooltip>
                        </template>
                        <v-card>
                            <br />
                            <br />
                            <v-card-text class="text-center"
                                >Are you sure that you want to
                                <b>delete</b> this <b>pipeline</b>?</v-card-text
                            >
                            <v-card-actions>
                                <v-spacer></v-spacer>
                                <v-btn
                                    color="red"
                                    text
                                    @click="deleteDialog = false"
                                    @click.stop="
                                        $emit('deletePipeline', pipeline)
                                    "
                                    :isVisible="false"
                                >
                                    Delete
                                </v-btn>
                                <v-btn
                                    color="accent"
                                    text
                                    @click="deleteDialog = false"
                                >
                                    Cancel
                                </v-btn>
                            </v-card-actions>
                        </v-card>
                    </v-dialog>
                </v-card-title>

                <v-expand-transition>
                    <div
                        v-show="!pipeline.minimized"
                        @click="redirectToPipelineDesigner"
                    >
                        <v-divider></v-divider>

                        <v-card-text>
                            <b> Description: </b>

                            <br />

                            <div>
                                {{ pipeline.description }}
                            </div>

                            <br />

                            <b> Executions: </b>

                            <br />

                            <div class="text-center">
                                <span :style="{ color: '#0692FD' }">{{
                                    this.finishedExecutions
                                }}</span>
                                of
                                <span :style="{ color: '#0692FD' }">{{
                                    this.pipelineExecutionStatus.length
                                }}</span>
                                executions finished.
                            </div>
                        </v-card-text>

                        <v-spacer></v-spacer>

                        <v-card-actions>
                            <v-row
                                class="ma-auto text-center d-flex align-end justify-end"
                            >
                                <div class="px-1">
                                    <v-tooltip top>
                                        <template
                                            v-slot:activator="{ on, attrs }"
                                        >
                                            <div class="text-center">
                                                <span
                                                    class="card-title-flex-box"
                                                    v-bind="attrs"
                                                    v-on="on"
                                                >
                                                    <v-btn
                                                        color="accent"
                                                        @click.stop="
                                                            redirectToConfigurePage
                                                        "
                                                    >
                                                        Configure
                                                    </v-btn>
                                                </span>
                                            </div>
                                        </template>
                                        <span>{{
                                            "Configure " + pipeline.id
                                        }}</span>
                                    </v-tooltip>
                                </div>

                                <v-dialog
                                    v-model="validationDialog"
                                    max-width="450"
                                >
                                    <template
                                        v-slot:activator="{
                                            on: dialog,
                                            attrs,
                                        }"
                                    >
                                        <div class="px-1">
                                            <v-tooltip top>
                                                <template
                                                    v-slot:activator="{
                                                        on: tooltip,
                                                    }"
                                                >
                                                    <div class="text-center">
                                                        <v-btn
                                                            color="accent"
                                                            v-bind="attrs"
                                                            v-on="{
                                                                ...tooltip,
                                                                ...dialog,
                                                            }"
                                                            @click.stop="
                                                                onValidateClick()
                                                            "
                                                        >
                                                            Validate
                                                        </v-btn>
                                                    </div>
                                                </template>
                                                <span>
                                                    {{
                                                        "Validate " +
                                                            pipeline.id
                                                    }}
                                                </span>
                                            </v-tooltip>
                                        </div>
                                    </template>
                                    <v-card>
                                        <div
                                            v-if="
                                                this.validationResult
                                                    .validationResult
                                            "
                                        >
                                            <br />
                                            <v-card-text class="text-center">
                                                <v-icon color="success" x-large>
                                                    mdi-checkbox-marked-circle
                                                </v-icon>

                                                <br />
                                                <br />

                                                This pipeline ({{
                                                    this.pipeline.id
                                                }}) is valid.
                                            </v-card-text>
                                        </div>
                                        <div
                                            v-if="
                                                !this.validationResult
                                                    .validationResult
                                            "
                                        >
                                            <br />
                                            <v-card-text class="text-center">
                                                <v-icon color="error" x-large>
                                                    mdi-alert-circle
                                                </v-icon>

                                                <br />
                                                <br />

                                                This pipeline ({{
                                                    this.pipeline.id
                                                }}) is <b>not</b> valid. Please,
                                                edit {{ this.pipeline.id }}.
                                                <br />
                                                <b>Error Message:</b>
                                                {{ this.errorMessage }}
                                            </v-card-text>
                                        </div>
                                        <v-card-actions>
                                            <v-spacer></v-spacer>
                                            <v-btn
                                                color="primary"
                                                text
                                                @click="
                                                    validationDialog = false
                                                "
                                            >
                                                Close
                                            </v-btn>
                                        </v-card-actions>
                                    </v-card>
                                </v-dialog>
                            </v-row>
                        </v-card-actions>
                    </div>
                </v-expand-transition>
            </v-card>
        </v-expand-transition>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Watch, Prop } from "vue-property-decorator";
import Component from "vue-class-component";
import axios from "axios";
import * as api from "@/data/api";
import {
    deleteMetaPipeline,
    getMetaPipeline,
    getMetaPipelines,
    validatePipelineById,
    getPipelineExecutions,
    fixedEncodeURIComponent,
} from "@/api";
import { Pipeline } from "@/data/Pipeline";

/**
 * Pipeline card component of the pipeline list layout for the Web UI.
 */
@Component({
    name: "PipelineCard",
    components: {},
})
export default class PipelineCard extends Vue {
    private deleteDialog = false;
    private validationDialog = false;
    private pipelineExecutionStatus: api.PipelineExecutionStatus[] = [];
    private finishedExecutions = 0;

    /**
     * Current pipeline validation result
     */
    private validationResult: api.PipelineValidationResult = {
        validationResult: true,
    };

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
     * Validates the MetaPipeline
     */
    private async onValidateClick(): Promise<void> {
        const metaPipeline = await getMetaPipeline(this.pipeline.id);
        if (metaPipeline != undefined) {
            try {
                const result = await axios.post(
                    "/api/validation",
                    metaPipeline
                );
                this.validationResult = result.data as api.PipelineValidationResult;
            } catch {
                // TODO global error handling
            }
        }
    }

    /**
     * Defines the visibility of the card.
     */
    @Prop({ type: Boolean })
    isVisible!: boolean;

    /**
     * The pipeline, which should be rendered in the card.
     */
    @Prop({ type: Object })
    pipeline!: Pipeline;

    /**
     * Vue: Run code after an instance is mounted.
     * (Loading the example data into the array before rendering the page.)
     */
    private async mounted(): Promise<void> {
        this.pipelineExecutionStatus =
            (await getPipelineExecutions(this.pipeline.id)) ?? [];
    }

    /**
     * Filters the pipeline execution status into just those whose status is either "Failed" or "Success" indicating that the pipeline execution has finished.
     */
    private get filteredExecutions(): api.PipelineExecutionStatus[] {
        return this.pipelineExecutionStatus.filter(
            (input) =>
                input.executionStatus == "Failed" ||
                input.executionStatus == "Success"
        );
    }

    /**
     * Computes the number of finished pipeline executions.
     */
    private get computeFinishedExecutions(): number {
        this.finishedExecutions = this.filteredExecutions.length;
        return this.finishedExecutions;
    }

    /**
     * Redirects the user to the pipeline designer of the current meta pipeline.
     */
    private redirectToPipelineDesigner(): void {
        this.$router.push(
            `/pipelines/${fixedEncodeURIComponent(this.pipeline.id)}`
        );
        getMetaPipeline(this.pipeline.id);
    }

    /**
     * Redirects the user to the configure page of the current meta pipeline.
     */
    private redirectToConfigurePage(): void {
        // ID missing?
        this.$router.push("/configure");
    }
}
</script>

<style>
.card-title-flex-box {
    flex: 1 0 0px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}
</style>
