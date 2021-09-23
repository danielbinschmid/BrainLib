<template>
    <div>
        <v-form>
            <v-container fluid>
                <v-card v-bind:class="[!isInSidebar ? 'pa-md-10' : 'pa-md-2']">
                    <v-row>
                        <v-col>
                            <v-row v-show="!isInSidebar">
                                <v-col>
                                    <input-renderer
                                        @currentValue="dataFrameInput = $event"
                                        :formInput="getDataFrameInput"
                                    />
                                </v-col>
                                <v-col>
                                    <input-renderer
                                        @currentValue="nameInput = $event"
                                        :formInput="getNameInput"
                                    />
                                </v-col>
                                <v-col>
                                    <input-renderer
                                        @currentValue="typeOfPlotInput = $event"
                                        :formInput="typeOfPlotOptions"
                                    />
                                </v-col>
                            </v-row>
                            <v-row v-show="isInSidebar">
                                <v-col>
                                    <input-renderer
                                        @currentValue="dataFrameInput = $event"
                                        :formInput="getDataFrameInput"
                                    />
                                </v-col>
                            </v-row>
                            <v-row v-show="isInSidebar">
                                <v-col>
                                    <input-renderer
                                        @currentValue="nameInput = $event"
                                        :formInput="getNameInput"
                                    />
                                </v-col>
                            </v-row>
                            <v-row v-show="isInSidebar">
                                <v-col>
                                    <input-renderer
                                        @currentValue="typeOfPlotInput = $event"
                                        :formInput="typeOfPlotOptions"
                                    />
                                </v-col>
                            </v-row>
                            <v-row>
                                <v-col
                                    v-for="input in visibleDefaultMetrics"
                                    :key="input.name"
                                >
                                    <input-renderer
                                        @currentValue="formOnChange"
                                        :formInput="input"
                                    />
                                </v-col>
                            </v-row>
                            <v-row>
                                <v-col
                                    v-for="input in visibleOtherMetrics"
                                    :key="input.name"
                                >
                                    <input-renderer
                                        @currentValue="formOnChange"
                                        :formInput="input"
                                    />
                                </v-col>
                            </v-row>
                            <div v-if="duplicateValueResolverIsNeeded()">
                                <v-alert type="info">
                                    Duplicate values have to be resolved before
                                    plot creation.
                                </v-alert>
                                <v-row>
                                    <v-col>
                                        <input-renderer
                                            @currentValue="formOnChange"
                                            :formInput="duplicateResolvers"
                                        />
                                    </v-col>
                                </v-row>
                                <v-row
                                    v-if="
                                        duplicateResolvers.model ===
                                        'Remainder config'
                                    "
                                >
                                    <v-col
                                        v-for="(
                                            input, index
                                        ) in calculateCurrentRemainderOptions()"
                                        :key="index"
                                    >
                                        <input-renderer
                                            @currentValue="formOnChange"
                                            :formInput="input"
                                        />
                                    </v-col>
                                </v-row>
                            </div>
                        </v-col>
                    </v-row>
                    <v-row>
                        <v-col>
                            <v-btn color="accent" @click="compute"
                                >Compute</v-btn
                            >
                        </v-col>
                    </v-row>
                </v-card>
            </v-container>
        </v-form>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import * as FormInput from "../../data/FormInput";
import * as form from "./form";
import InputRenderer from "./InputRenderer.vue";
import * as api from "../../data/api";
import { PlotType } from "../../data/PlotType";
import {
    DataFrameEntry,
    DataFrameRow,
    filter_for_remainder_config,
} from "../../data/Plot";
import { getAllPipelineExecutions, getDataFrame } from "../../api";

/**
 * Main component of the plots' form for the users input in Web UI.
 */
@Component({
    name: "ComputePlotForm",
    components: {
        InputRenderer,
    },
})
export default class ComputePlotForm extends Vue {
    /**
     * Available data for plot and input form rendering.
     */
    @Prop()
    dataFrame!: api.DataFrame;

    /**
     * All assigned names of the plots.
     */
    @Prop()
    plotNames!: string[];

    /**
     * Flag to specify if component is used in sidebar.
     */
    @Prop()
    isInSidebar!: boolean;
    private executionStatus: api.PipelineExecutionStatus[] = [];
    private availableDataFrameIDs: string[] = [];
    private selectedDataFrame: api.DataFrame = {
        id: "",
        data: [],
        dataType: {},
    };

    private selectedFormInputs: {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
    };
    private typeOfPlotInput: FormInput.IFormInput =
        FormInput.generateAutocomplete(
            "Type of Plot",
            Object.values(PlotType),
            true,
            true
        );
    private nameInput: FormInput.IFormInput = FormInput.generateTextField(
        "Name of Plot",
        true,
        true
    );

    private dataFrameInput: FormInput.IFormInput =
        FormInput.generateAutocomplete("DataFrame", ["1"], true, true);

    private duplicateResolvers: FormInput.IFormInput =
        FormInput.generateAutocomplete(
            "Available duplicate resolvers",
            ["Remainder config", "Average"],
            true,
            true
        );

    private remainderOptions!: FormInput.IFormInput[];

    mockRemainderParameters(): FormInput.IFormInput[] {
        const mockSet1: Set<
            string | number | boolean | string[] | number[] | boolean[]
        > = new Set();
        mockSet1.add("1");
        mockSet1.add("2");
        const mockSet2: Set<
            string | number | boolean | string[] | number[] | boolean[]
        > = new Set();
        mockSet1.add("3");
        mockSet1.add("4");
        const mockSet3: Set<
            string | number | boolean | string[] | number[] | boolean[]
        > = new Set();
        mockSet1.add("1");
        mockSet1.add("2");
        mockSet1.add("3");

        const mockList1 = Array.from(mockSet1);
        const mockList2 = Array.from(mockSet1);
        const mockList3 = Array.from(mockSet1);

        let mockRemainderParameters: FormInput.IFormInput[] = [];
        mockRemainderParameters.push(
            FormInput.generateAutocomplete("a", mockList1, true, true)
        );
        mockRemainderParameters.push(
            FormInput.generateAutocomplete("b", mockList2, true, true)
        );
        mockRemainderParameters.push(
            FormInput.generateAutocomplete("c", mockList3, true, true)
        );

        return mockRemainderParameters;
    }

    /**
     * Calculates all options for specific remainder configs.
     * Collects all possible metric values.
     * @param keyColumns
     * @param metricColumns
     * @param remainderConfig
     * @returns
     */
    calculateRemainderOptions(
        dataFrame: api.DataFrame,
        keyColumns: string[],
        metricColumns: string[],
        remainderConfig: DataFrameEntry[]
    ): FormInput.IFormInput[] {
        dataFrame = filter_for_remainder_config(
            dataFrame,
            keyColumns,
            metricColumns,
            remainderConfig
        );

        let resulting_input_renderer_values: {
            [name: string]: Set<
                string | number | boolean | string[] | number[] | boolean[]
            >;
        } = {};

        let columnsWithoutKeyColumns: string[] = [];

        for (const key in dataFrame.data[0]) {
            if (!keyColumns.includes(key) && !metricColumns.includes(key)) {
                columnsWithoutKeyColumns.push(key);
            }
        }

        for (const column of columnsWithoutKeyColumns) {
            resulting_input_renderer_values[column] = new Set();
        }

        for (const entry of dataFrame.data) {
            for (const column of columnsWithoutKeyColumns) {
                resulting_input_renderer_values[column].add(entry[column]);
            }
        }

        return this.convertInputRendererValuesToFormInput(
            resulting_input_renderer_values
        );
    }

    /**
     * Converts input renderer values to a IFormInput.
     * @params inputRendererValues
     * @returns
     */
    convertInputRendererValuesToFormInput(inputRendererValues: {
        [name: string]: Set<
            string | number | boolean | string[] | number[] | boolean[]
        >;
    }): FormInput.IFormInput[] {
        let remainderParameters: FormInput.IFormInput[] = [];
        for (const inputRendererValue in inputRendererValues) {
            const inputRendererValueList = Array.from(
                inputRendererValues[inputRendererValue]
            );
            remainderParameters.push(
                FormInput.generateAutocomplete(
                    inputRendererValue,
                    inputRendererValueList,
                    true,
                    true
                )
            );
        }

        return remainderParameters;
    }
    calculateCurrentRemainderOptions(): FormInput.IFormInput[] {
        let keyColumns: string[] = [];
        let metricColumns: string[] = [];

        for (const data of this.visibleDefaultMetrics) {
            if (data.visible) {
                keyColumns.push(data.model as any);
            }
        }
        for (const data of this.visibleOtherMetrics) {
            if (data.visible) {
                metricColumns.push(data.model as any);
            }
        }

        let remainderConfig: DataFrameEntry[] = [];
        if (this.remainderOptions != undefined) {
            for (const data of this.remainderOptions) {
                if (data.visible) {
                    remainderConfig.push({
                        column: data.name,
                        value: data.model,
                    });
                }
            }
        }

        const remainderOptions: FormInput.IFormInput[] =
            this.calculateRemainderOptions(
                this.dataFrame,
                keyColumns,
                metricColumns,
                remainderConfig
            );

        return remainderOptions;
    }

    duplicateValueResolverIsNeeded(): boolean {
        return true;
    }

    /**
     * Get the data for plot computation out of the form, only if
     * all required inputs are filled out.
     */
    compute(): void {
        let plot: api.Plot = {
            id: this.plotNameAlreadyExists(),
            executionID: "",
            type: String(this.typeOfPlotInput.model),
            data: this.getFormData(),
        };
        if (this.isFormComplete()) {
            this.$emit("compute", plot);
        }
    }

    /**
     * Getter for the available form inputs and controls.
     *
     * @returns the default list and the list of other metrics
     *          with the form inputs available for the current
     *          selected type of plot
     */
    get formInputs(): {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
    } {
        return this.selectedFormInputs;
    }

    /**
     * Getter for the available types of plots.
     *
     * @returns the IFormInput with type of plot
     */
    get typeOfPlotOptions(): FormInput.IFormInput {
        return this.typeOfPlotInput;
    }

    /**
     * Getter for the name input text field.
     *
     * @returns the IFormInput for the name input
     */
    get getNameInput(): FormInput.IFormInput {
        return this.nameInput;
    }

    /**
     * Getter for the data frame input.
     *
     * @returns the IFormInput for the data frame input
     */
    get getDataFrameInput(): FormInput.IFormInput {
        return this.dataFrameInput;
    }

    /**
     * Getter for the current selected data frame ID.
     *
     * @returns the current selected data frame ID
     */
    get getSelectedDataFrameID(): string {
        return this.getDataFrameInput.model.toString();
    }

    /**
     * Getter for the visible form inputs in other metrics.
     */
    get visibleOtherMetrics(): FormInput.IFormInput[] {
        return this.formInputs.otherMetrics.filter(
            (input) => input.visible == true
        );
    }

    /**
     * Getter for the visible form inputs in other metrics.
     */
    get visibleDefaultMetrics(): FormInput.IFormInput[] {
        return this.formInputs.default.filter((input) => input.visible == true);
    }

    /**
     * Checks if the form is complete.
     */
    isFormComplete(): boolean {
        let complete = true;

        for (let key of Object.keys(this.getFormData())) {
            if (
                this.getFormData()[key] == undefined ||
                this.getFormData()[key] == ""
            ) {
                complete = false;
            }
        }

        return complete;
    }

    /**
     * Checks if the plot name already exists.
     *
     * @returns the name unchanged if it doesn't exist, adds "_counter" to the name otherwise
     */
    plotNameAlreadyExists(): string {
        const nameInput: string = this.getNameInput.model
            .toString()
            .replace(/\s/g, "");

        let counter = 0;
        for (let name of this.plotNames) {
            let suffixLength = counter.toString().length + 1;
            if (name == nameInput) {
                counter++;
            } else if (name.slice(0, -suffixLength) == nameInput) {
                counter++;
            }
        }
        return this.plotNames.includes(nameInput)
            ? nameInput + "_" + counter
            : nameInput;
    }

    /**
     * Getter for the filled in data in the form.
     *
     * @returns a map of all filled in data in the form
     */
    getFormData(): { [name: string]: any } {
        const formData: { [name: string]: any } = {};

        formData[this.getDataFrameInput.name] = this.getDataFrameInput.model;
        formData[this.getNameInput.name] = this.plotNameAlreadyExists();
        formData[this.typeOfPlotOptions.name] = this.typeOfPlotOptions.model;

        for (const data of this.formInputs.default) {
            if (data.visible) {
                formData[data.name] = data.model;
            }
        }

        for (const data of this.formInputs.otherMetrics) {
            if (data.visible) {
                formData[data.name] = data.model;
            }
        }

        return formData;
    }

    /**
     * Adjust the form if the values change.
     *
     * @param input which value has changed
     */
    formOnChange(input: FormInput.IFormInput): void {
        if (input.parent) {
            FormInput.changeChildVisibility(input, this.formInputs);
        }
    }

    /**
     * Changes the displayed form, depending on the selected type of plot.
     */
    @Watch("typeOfPlotOptions.model")
    selectFormType(): void {
        if (this.typeOfPlotOptions.model == PlotType.LINE_CHART) {
            this.selectedFormInputs = form.getLineChartInputs(this.dataFrame);
        } else if (this.typeOfPlotOptions.model == PlotType.BAR_CHART) {
            this.selectedFormInputs = form.getBarChart(this.dataFrame);
        } else if (this.typeOfPlotOptions.model == PlotType.SCATTER_PLOT) {
            this.selectedFormInputs = form.getScatterPlot(this.dataFrame);
        } else if (this.typeOfPlotOptions.model == PlotType.HEAT_MAP) {
            this.selectedFormInputs = form.getHeatMap(this.dataFrame);
        } else if (this.typeOfPlotOptions.model == PlotType.CONFUSION_MATRIX) {
            this.selectedFormInputs = form.getConfusionMatrix(this.dataFrame);
        } else {
            this.selectedFormInputs = {
                default: [],
                otherMetrics: [],
            };
        }
    }

    /**
     * Get all available data frame IDs.
     *
     * @returns a array of all data frame IDs
     */
    private getAvailableDataFrameIDs(): string[] {
        const availableIDs: string[] = [];

        for (let execution of this.executionStatus) {
            const dataFrameID = execution.dataFrameID;
            if (dataFrameID != undefined) {
                availableIDs.push(dataFrameID);
            }
        }

        return availableIDs;
    }

    /**
     * Get the selected data frame.
     */
    @Watch("dataFrameInput.model")
    private async requestSelectedDataFrame(): Promise<void> {
        if (this.availableDataFrameIDs.length > 0) {
            if (
                this.availableDataFrameIDs.includes(this.getSelectedDataFrameID)
            ) {
                this.selectedDataFrame = (await getDataFrame(
                    this.getSelectedDataFrameID
                )) ?? {
                    id: "",
                    data: [],
                    dataType: {},
                };
            }
        }
    }

    /**
     * Vue mounted(): https://v3.vuejs.org/api/options-lifecycle-hooks.html#mounted
     */
    private async mounted(): Promise<void> {
        this.executionStatus = ((await getAllPipelineExecutions()) ?? []).map(
            (execution) => ({
                ...execution,
            })
        );
        this.availableDataFrameIDs = this.getAvailableDataFrameIDs();
    }
}
</script>
