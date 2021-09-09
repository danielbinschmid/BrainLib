<template>
    <div>
        <v-expand-transition>
            <v-card
                :ripple="false"
                class="pa-md-4 mx-auto"
                v-if="isVisible"
                @click.stop="$emit('update:minimized', !pipeline.minimized)"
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
                                    color="grey"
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
                        @click.stop="$emit('selectPipeline', pipeline)"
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
                            <br />

                            <b> Status: </b>

                            <v-tooltip top>
                                <template v-slot:activator="{ on, attrs }">
                                    <div
                                        class="text-center"
                                        v-if="
                                            pipeline.status === 'Initializing'
                                        "
                                    >
                                        <span
                                            class="card-title-flex-box"
                                            v-bind="attrs"
                                            v-on="on"
                                        >
                                            <v-icon x-large color="accent">
                                                mdi-cached
                                            </v-icon>
                                        </span>
                                    </div>
                                </template>
                                <span>{{ "Initializing" }}</span>
                            </v-tooltip>

                            <v-tooltip top>
                                <template v-slot:activator="{ on, attrs }">
                                    <div
                                        class="text-center"
                                        v-if="pipeline.status === 'Pending'"
                                    >
                                        <span
                                            class="card-title-flex-box"
                                            v-bind="attrs"
                                            v-on="on"
                                        >
                                            <v-icon x-large color="accent">
                                                mdi-history
                                            </v-icon>
                                        </span>
                                    </div>
                                </template>
                                <span>{{ "Pending" }}</span>
                            </v-tooltip>

                            <v-tooltip top>
                                <template v-slot:activator="{ on, attrs }">
                                    <div
                                        class="text-center"
                                        v-if="pipeline.status === 'Running'"
                                    >
                                        <span
                                            class="card-title-flex-box"
                                            v-bind="attrs"
                                            v-on="on"
                                        >
                                            <v-progress-circular
                                                indeterminate
                                                color="accent"
                                                :size="35"
                                            >
                                            </v-progress-circular>
                                        </span>
                                    </div>
                                </template>
                                <span>{{ "Running" }}</span>
                            </v-tooltip>

                            <v-tooltip top>
                                <template v-slot:activator="{ on, attrs }">
                                    <div
                                        class="text-center"
                                        v-if="pipeline.status === 'Paused'"
                                    >
                                        <span
                                            class="card-title-flex-box"
                                            v-bind="attrs"
                                            v-on="on"
                                        >
                                            <v-icon x-large color="accent">
                                                mdi-pause-circle
                                            </v-icon>
                                        </span>
                                    </div>
                                </template>
                                <span>{{ "Paused" }}</span>
                            </v-tooltip>

                            <v-tooltip top>
                                <template v-slot:activator="{ on, attrs }">
                                    <div
                                        class="text-center"
                                        v-if="pipeline.status === 'Failed'"
                                    >
                                        <span
                                            class="card-title-flex-box"
                                            v-bind="attrs"
                                            v-on="on"
                                        >
                                            <v-icon x-large color="red">
                                                mdi-close-circle
                                            </v-icon>
                                        </span>
                                    </div>
                                </template>
                                <span>{{ "Failed" }}</span>
                            </v-tooltip>

                            <v-tooltip top>
                                <template v-slot:activator="{ on, attrs }">
                                    <div
                                        class="text-center"
                                        v-if="pipeline.status === 'Success'"
                                    >
                                        <span
                                            class="card-title-flex-box"
                                            v-bind="attrs"
                                            v-on="on"
                                        >
                                            <v-icon x-large color="green">
                                                mdi-checkbox-marked-circle
                                            </v-icon>
                                        </span>
                                    </div>
                                </template>
                                <span>{{ "Success" }}</span>
                            </v-tooltip>

                            <v-tooltip top>
                                <template v-slot:activator="{ on, attrs }">
                                    <div
                                        class="text-center"
                                        v-if="pipeline.status === 'New'"
                                    >
                                        <span
                                            class="card-title-flex-box"
                                            v-bind="attrs"
                                            v-on="on"
                                        >
                                            <v-icon x-large color="pink">
                                                mdi-new-box
                                            </v-icon>
                                        </span>
                                    </div>
                                </template>
                                <span>{{ "New" }}</span>
                            </v-tooltip>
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
                                                    <v-btn color="accent" @click="redirectToConfigurePage">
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
                                                    <v-btn color="accent">
                                                        Validate
                                                    </v-btn>
                                                </span>
                                            </div>
                                        </template>
                                        <span>{{
                                            "Validate " + pipeline.id
                                        }}</span>
                                    </v-tooltip>
                                </div>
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
import { Prop } from "vue-property-decorator";
import Component from "vue-class-component";
import { IPipeline } from "../data/Pipeline";
import axios from "axios";
import * as api from "../data/api";
import {
    deleteMetaPipeline,
    getMetaPipeline,
    getMetaPipelines,
    addMetaPipeline,
} from "../api";

/**
 * Pipeline card component of the pipeline list layout for the Web UI.
 */
@Component({
    name: "PipelineCard",
    components: {},
})
export default class PipelineCard extends Vue {
    private deleteDialog = false;

    /**
     * Defines the visibility of the card.
     */
    @Prop({ type: Boolean })
    isVisible!: boolean;

    /**
     * The pipeline, which should be rendered in the card.
     */
    @Prop({ type: Object })
    pipeline!: IPipeline;

    @Prop({ type: Object }) ///////////////////////////
    metaPipeline!: api.MetaPipelineSummary;

    private redirectToPipelineDesigner(): void {
        this.$router.push("/pipelines/" + this.pipeline.id); //this.metaPipeline.id
        getMetaPipeline(this.pipeline.id); //this.metaPipeline.id
    }

    private redirectToConfigurePage(): void { // ID missing?
        this.$router.push("/configure/");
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
