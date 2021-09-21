<template>
    <div>
        <v-expand-transition>
            <v-card
                :ripple="false"
                class="pa-md-4 mx-auto"
                @click.stop="execution.minimized = !execution.minimized"
            >
                <v-card-title
                    ><v-tooltip top>
                        <template v-slot:activator="{ on, attrs }">
                            <span
                                class="card-title-flex-box"
                                v-bind="attrs"
                                v-on="on"
                                >{{ execution.id }}</span
                            >
                        </template>
                        <span v-if="!execution.minimized">{{
                            "Minimize"
                        }}</span>
                        <span v-if="execution.minimized">{{ "Maximize" }}</span>
                    </v-tooltip>
                    <v-tooltip top>
                        <template v-slot:activator="{ on, attrs }">
                            <span v-bind="attrs" v-on="on">
                                <v-btn icon color="accent">
                                    <v-icon v-show="!execution.minimized"
                                        >mdi-window-minimize</v-icon
                                    >
                                    <v-icon v-show="execution.minimized"
                                        >mdi-window-maximize</v-icon
                                    >
                                </v-btn>
                            </span>
                        </template>
                        <span v-if="!execution.minimized">{{
                            "Minimize"
                        }}</span>
                        <span v-if="execution.minimized">{{ "Maximize" }}</span>
                    </v-tooltip>
                </v-card-title>
                <v-divider></v-divider>
                <v-expand-transition>
                    <div v-show="!execution.minimized" class="my-4">
                        <p><b>Pipeline:</b> {{ execution.metaPipelineID }}</p>
                        <p>
                            <b>Pipeline Description:</b>
                            {{ getPipelineDescription }}
                        </p>

                        <p>
                            <b>Execution Status:</b>
                            {{ execution.executionStatus }}
                        </p>

                        <status-renderer :status="execution.executionStatus" />

                        <p
                            v-if="execution.executionStatus == 'Failed'"
                            style="color: red"
                        >
                            <br />
                            <b>ERROR!: </b>{{ execution.failureMessage }}
                        </p>
                        <div
                            v-if="
                                execution.executionStatus == 'Running' ||
                                execution.executionStatus == 'Paused'
                            "
                        >
                            <br />
                            <v-progress-linear :value="progress" height="25">
                                <strong>{{ Math.ceil(progress) }}%</strong>
                            </v-progress-linear>
                        </div>
                    </div>
                </v-expand-transition>
            </v-card>
        </v-expand-transition>
    </div>
</template>
<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import StatusRenderer from "../pipeline-executions/StatusRenderer.vue";
import { Execution } from "../../data/Execution";
import { getMetaPipeline, fixedEncodeURIComponent } from "../../api";
import { MetaPipeline } from "../../data/api";

@Component({
    name: "ExecutionCard",
    components: {
        StatusRenderer,
    },
})
export default class ExecutionCard extends Vue {
    /**
     * Pipeline execution of which the status should be rendered.
     */
    @Prop({ type: Object })
    execution!: Execution;

    private pipeline: MetaPipeline | null = null;

    /**
     * Getter for the pipeline description.
     *
     * @returns the pipeline description
     */
    private get getPipelineDescription(): string {
        return this.pipeline?.description ?? "";
    }

    /**
     * Getter for the progress of the pipeline execution.
     *
     * @returns the progress of the pipeline execution
     */
    private get progress(): number {
        let finishedSubExecutions = this.execution.finishedSubExecutions;
        let totalSubExecutions = this.execution.totalSubExecutions;

        if (
            finishedSubExecutions != undefined &&
            totalSubExecutions != undefined
        ) {
            return (finishedSubExecutions / totalSubExecutions) * 100;
        } else {
            return 0;
        }
    }

    /**
     * Request the corresponding pipeline to the execution.
     */
    @Watch("execution")
    private async getPipeline(): Promise<void> {
        this.pipeline =
            (await getMetaPipeline(
                fixedEncodeURIComponent(this.execution.metaPipelineID)
            )) ?? null;
    }

    /**
     * Vue mounted(): https://v3.vuejs.org/api/options-lifecycle-hooks.html#mounted
     */
    private async mounted(): Promise<void> {
        this.getPipeline();
    }
}
</script>
