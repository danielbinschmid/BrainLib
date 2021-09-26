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
                                        v-if="executionsInput != undefined"
                                        @currentValue="formOnChangeQueryDataset"
                                        :formInput="executionsInput"
                                    />
                                </v-col>
                                <v-col>
                                    <input-renderer
                                        v-if="getNameInput != undefined"
                                        @currentValue="nameInput = $event"
                                        :formInput="getNameInput"
                                    />
                                </v-col>
                                <v-col>
                                    <input-renderer
                                        v-if="typeOfPlotOptions != undefined"
                                        @currentValue="typeOfPlotInput = $event"
                                        :formInput="typeOfPlotOptions"
                                    />
                                </v-col>
                            </v-row>
                            <v-row v-show="isInSidebar">
                                <v-col>
                                    <input-renderer
                                        v-if="executionsInput != undefined"
                                        @currentValue="input = $event"
                                        :formInput="executionsInput"
                                    />
                                </v-col>
                            </v-row>
                            <v-row v-show="isInSidebar">
                                <v-col>
                                    <input-renderer
                                        v-if="executionsInput != undefined"
                                        @currentValue="input = $event"
                                        :formInput="executionsInput"
                                    />
                                </v-col>
                            </v-row>
                            <v-row v-show="isInSidebar">
                                <v-col>
                                    <input-renderer
                                        v-if="getNameInput != undefined"
                                        @currentValue="nameInput = $event"
                                        :formInput="getNameInput"
                                    />
                                </v-col>
                            </v-row>
                            <v-row v-show="isInSidebar">
                                <v-col>
                                    <input-renderer
                                        v-if="typeOfPlotOptions != undefined"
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
                                        v-if="input != undefined"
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
                                        v-if="input != undefined"
                                        @currentValue="formOnChange"
                                        :formInput="input"
                                    />
                                </v-col>
                            </v-row>
                            <div>
                                <div v-if="remainderConfigAlertVisible()">
                                    <v-alert
                                        type="info"
                                        v-if="!remainderConfigInputAccepted()"
                                    >
                                        Duplicate values have to be resolved
                                        before plot creation.
                                    </v-alert>
                                    <v-alert
                                        type="success"
                                        v-if="remainderConfigInputAccepted()"
                                    >
                                        Duplicate values have been resolved
                                        properly.
                                    </v-alert>
                                </div>
                                <v-row>
                                    <v-col>
                                        <input-renderer
                                            @currentValue="
                                                formOnChangeDuplicateResolver
                                            "
                                            :formInput="duplicateResolvers"
                                        />
                                    </v-col>
                                </v-row>
                                <div
                                    v-if="
                                        duplicateResolvers.model ===
                                        'Remainder config'
                                    "
                                >
                                    <v-row
                                        v-for="(
                                            remainderOptions,
                                            indexRemainderOption
                                        ) in remainderOptionList"
                                        :key="indexRemainderOption"
                                    >
                                        <v-col
                                            v-for="(
                                                input, index
                                            ) in remainderOptions.option"
                                            :key="index"
                                        >
                                            <input-renderer
                                                @currentValue="
                                                    formOnChangeRemainderConfigValue(
                                                        $event,
                                                        indexRemainderOption
                                                    )
                                                "
                                                :formInput="input"
                                            />
                                        </v-col>
                                    </v-row>
                                </div>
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
import { getDataframeById, getAllPipelineExecutions } from "../../api";
import { PlotType } from "../../data/PlotType";
import {
    DataFrameEntry,
    DataFrameRow,
    toCases,
    DuplicateValueResolverResult,
    filterForSingleRemaindingConfig,
    filterForRemaindingConfigs,
    RemainderConfig,
} from "../../data/Plot";
import {
    getSimpleExampleDataFrame,
    getExampleDataFrame,
    getExampleDataFrameTwoConfigCrossProducts,
    getSimpleExampleDataFrameTwoConfigCrossProducts,
} from "../../data/ExampleDataFrames";
import { isUndefined } from "lodash";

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
    // ----------------------Properties---------------------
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
    // -----------------------------------------------------

    // ----------------------fields-------------------------
    private dataFrame: api.DataFrame | null = null;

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

    private executions: api.PipelineExecutionStatus[] | null = null;

    private executionsInput: FormInput.IFormInput | null = null;

    private duplicateResolvers: FormInput.IFormInput =
        FormInput.generateAutocomplete(
            "Available duplicate resolvers",
            ["Remainder config", "Average"],
            true,
            true
        );

    private remainderOptionList: { option: FormInput.IFormInput[] | null }[] = [
        { option: null },
    ];
    // -----------------------------------------------------

    // ----------------------Events-------------------------

    async mounted(): Promise<void> {
        let executions = await getAllPipelineExecutions();
        if (executions != undefined) {
            executions.filter((execution) => {
                if (execution.executionStatus != undefined) {
                    return execution.executionStatus == "Success";
                } else {
                    return false;
                }
            });
            this.executions = executions;

            this.executionsInput = FormInput.generateAutocomplete(
                "Execution ID",
                this.executions.map((execution) => {
                    return execution.id;
                }),
                true,
                true
            );
        }
    }

    /**
     * Get the data for plot computation out of the form, only if
     * all required inputs are filled out.
     */
    compute(): void {
        //if (this.isFormComplete()) {
        //  this.$emit("compute", this.typeOfPlotOptions.model);
        //}{
        if (this.remainderConfigInputAccepted()) {
            this.$emit("compute", this.getFormData, this.dataFrame);
        } else {
            console.log("remainderConfigInputNotAccepted");
        }
<<<<<<< HEAD
=======
      });
      this.executions = executions;
      this.executionsInput = FormInput.generateAutocomplete(
        "Execution ID",
        this.executions.map((execution) => {
          if (execution.id != undefined) {
            return execution.id;
          }
        }),
        true,
        true
      );
>>>>>>> 421a19a905f9dd4260a20b3064e6c93b734e36fb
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
     * Adjust the form if the values change.
     *
     * @param input which value has changed
     */
    async formOnChangeQueryDataset(input: FormInput.IFormInput): Promise<void> {
        if (this.executionsInput != undefined) {
            if (this.executionsInput.model != undefined) {
                console.log(this.executionsInput.model);
                let dataFrame = await getDataframeById(
                    this.executionsInput.model as any
                );
                if (dataFrame != undefined) {
                    this.dataFrame = dataFrame;
                }
                console.log(this.dataFrame);
            }
        }
    }

    /**
     * Adjust the duplicate form if the values change.
     *
     * @param input which value has changed
     */
    formOnChangeDuplicateResolver(input: FormInput.IFormInput): void {
        if (input.model == "Remainder config") {
            this.calculateCurrentRemainderOptions(0);
        }
    }

    /**
     * Adjust the duplicate form if the values change.
     *
     * @param input which value has changed
     */
    formOnChangeRemainderConfigValue(
        input: FormInput.IFormInput,
        indexRemainderOption: number
    ): void {
        this.calculateCurrentRemainderOptions(indexRemainderOption);
        this.spawnNewRemainderConfig();
    }

    /**
     * Changes the displayed form, depending on the selected type of plot.
     */
    @Watch("typeOfPlotOptions.model")
    selectFormType(): void {
        console.log("start");
        if (this.typeOfPlotOptions.model == PlotType.LINE_CHART) {
            this.selectedFormInputs = form.getLineChartInputs(this.dataFrame);
            console.log("end");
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
<<<<<<< HEAD
    // -----------------------------------------------------

    // -------------Remainder-Config-Methods----------------
    /**
     * Calculates all options for specific remainder configs.
     * Collects all possible metric values.
     * @param keyColumns
     * @param metricColumns
     * @param remainderConfig
     * @returns
=======
  }
  // -----------------------------------------------------

  // -------------Remainder-Config-Methods----------------
    /**
     * Calculates all options for specific remainder configs.
     * Collects all possible metric values.
     * @param keyColumns the key colums of the plot.
     * @param metricColumns the metric columns of the plot.
     * @param remainderConfig the RemainderConfig.
     * @returns a remainderOption
>>>>>>> 421a19a905f9dd4260a20b3064e6c93b734e36fb
     */
    calculateRemainderOptions(
        currentValues: string[],
        dataFrame: api.DataFrame,
        keyColumns: string[],
        metricColumns: string[],
        remainderConfig: DataFrameEntry[]
    ): FormInput.IFormInput[] {
        dataFrame = filterForSingleRemaindingConfig(
            dataFrame,
            keyColumns,
            metricColumns,
            remainderConfig
        );

        let resultingInputRendererValues: {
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
            resultingInputRendererValues[column] = new Set();
        }

        let dataFrameCaseData: Map<string, DataFrameRow[]> = toCases(
            dataFrame,
            keyColumns
        );
        dataFrameCaseData = new Map(
            [...dataFrameCaseData].filter(([key, value]) => value.length > 1)
        );

        dataFrame.data = dataFrame.data.filter((data) => {
            let anyCaseMatches = false;
            for (const [key, value] of dataFrameCaseData) {
                let allValuesMatch = true;
                for (const keyColumn of keyColumns) {
                    let columnValue = value[0].entries[keyColumn].value;
                    if (data[keyColumn] != columnValue) {
                        allValuesMatch = false;
                    }
                }
                anyCaseMatches = anyCaseMatches || allValuesMatch;
            }
            return anyCaseMatches;
        });

        for (const entry of dataFrame.data) {
            for (const column of columnsWithoutKeyColumns) {
                resultingInputRendererValues[column].add(entry[column]);
            }
        }

        return this.convertInputRendererValuesToFormInput(
            currentValues,
            resultingInputRendererValues
        );
    }

    /**
     * Converts input renderer values to a IFormInput.
     * @params inputRendererValues
     * @returns
     */
    convertInputRendererValuesToFormInput(
        currentValues: string[],
        inputRendererValues: {
            [name: string]: Set<
                string | number | boolean | string[] | number[] | boolean[]
            >;
        }
    ): FormInput.IFormInput[] {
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

        let i = 0;
        for (const value of currentValues) {
            const currentRemainderParameter = remainderParameters[i];
            if (currentRemainderParameter != undefined) {
                if (currentRemainderParameter.items != undefined) {
                    if (value != undefined) {
                        currentRemainderParameter.items.push(value);
                    }
                }
                currentRemainderParameter.model = value;
            }
            i++;
        }

        return remainderParameters;
    }

    /**
     *
     */
    private remainderConfigFromRemainderOptions(
        remainderOption: FormInput.IFormInput[] | null
    ): DataFrameEntry[] {
        let remainderConfig: DataFrameEntry[] = [];
        if (remainderOption != undefined && remainderOption != null) {
            for (const data of remainderOption) {
                if (data.model !== "" && data.model != undefined) {
                    remainderConfig.push({
                        column: data.name,
                        value: data.model,
                    });
                }
            }
        }
        return remainderConfig;
    }

    /**
     *
     */
    calculateCurrentRemainderOptions(indexRemainderOption: number): void {
        const keyColumns: string[] = this.keyColumns;
        const metricColumns: string[] = this.metricColumns;

        if (this.dataFrame != undefined) {
            let currentDataFrame = this.dataFrame;
            currentDataFrame = filterForRemaindingConfigs(
                this.dataFrame,
                keyColumns,
                metricColumns,
                this.previousRemainderConfigs
            );

            const remainderConfig = this.remainderConfigFromRemainderOptions(
                this.remainderOptionList[this.remainderOptionList.length - 1]
                    .option
            );
            currentDataFrame = filterForSingleRemaindingConfig(
                currentDataFrame,
                keyColumns,
                metricColumns,
                remainderConfig
            );

            let currentValues: string[] = [];
            const rem = this.remainderOptionList[indexRemainderOption].option;
            if (rem != undefined) {
                currentValues = rem.map((input) => input.model as any);
            }

            const remainderOptions: FormInput.IFormInput[] =
                this.calculateRemainderOptions(
                    currentValues,
                    currentDataFrame,
                    keyColumns,
                    metricColumns,
                    remainderConfig
                );

            if (this.remainderOptionList != undefined) {
                this.remainderOptionList[indexRemainderOption].option =
                    remainderOptions;
            }
        }
<<<<<<< HEAD
    }

    /**
     *
     */
    private spawnNewRemainderConfig(): void {
        const keyColumns: string[] = this.keyColumns;
        const metricColumns: string[] = this.metricColumns;
        if (this.dataFrame != undefined) {
            let currentDataFrame = this.dataFrame;
            const previousRemainderConfigs: RemainderConfig[] =
                this.previousRemainderConfigs;
            if (previousRemainderConfigs.length != 0) {
                currentDataFrame = filterForRemaindingConfigs(
                    this.dataFrame,
                    keyColumns,
                    metricColumns,
                    previousRemainderConfigs
                );
            }
            const remainderConfig = this.remainderConfigFromRemainderOptions(
                this.remainderOptionList[this.remainderOptionList.length - 1]
                    .option
            );
            currentDataFrame = filterForSingleRemaindingConfig(
                currentDataFrame,
                keyColumns,
                metricColumns,
                remainderConfig
            );
            const cases = toCases(currentDataFrame, keyColumns);
            let singleFinishedMaybeSpawnNew = true;
            for (const [key, value] of cases) {
                if (value.length > 1) {
                    singleFinishedMaybeSpawnNew = false;
                }
            }
            if (singleFinishedMaybeSpawnNew) {
                let spawnNew = false;

                const allCurrentDataFrame = filterForRemaindingConfigs(
                    this.dataFrame,
                    keyColumns,
                    metricColumns,
                    this.currentRemainderConfigs
                );
                const casesAll = toCases(allCurrentDataFrame, keyColumns);
                for (const [key, value] of casesAll) {
                    if (value.length > 1) {
                        spawnNew = true;
                    }
                }
                if (spawnNew) {
                    this.remainderOptionList.push({ option: null });
                    this.calculateCurrentRemainderOptions(
                        this.remainderOptionList.length - 1
                    );
                }
            }
=======
        
        currentRemainderParameter.model = value;
      }
      i++;
    }

    return remainderParameters;
  }

  /**
   * Extracts the RemainderConfig from a remainderOption.
   * @param remainderOption the remainderOption with the informations for the RemainderConfig.
   * @returns the entries of the RemainderConfig
   */
  private remainderConfigFromRemainderOptions(
    remainderOption: FormInput.IFormInput[] | null
  ): DataFrameEntry[] {
    let remainderConfig: DataFrameEntry[] = [];
    if (remainderOption != undefined && remainderOption != null) {
      for (const data of remainderOption) {
        if (data.model !== "" && data.model != undefined) {
          remainderConfig.push({
            column: data.name,
            value: data.model,
          });
>>>>>>> 421a19a905f9dd4260a20b3064e6c93b734e36fb
        }
    }
<<<<<<< HEAD
=======
    return remainderConfig;
  }

    /**
     * Updates the remainder option with index indexRemainderOption of the remainderOptionList.
     * @param indexRemainderOption the index of the remainder option.
     */
    calculateCurrentRemainderOptions(indexRemainderOption: number): void {
      const keyColumns: string[] = this.keyColumns;
      const metricColumns: string[] = this.metricColumns;

    if (this.dataFrame != undefined) {
      let currentDataFrame = this.dataFrame;
      currentDataFrame = filterForRemaindingConfigs(
        this.dataFrame,
        keyColumns,
        metricColumns,
        this.previousRemainderConfigs
      );

      const remainderConfig = this.remainderConfigFromRemainderOptions(
        this.remainderOptionList[this.remainderOptionList.length - 1].option
      );
      currentDataFrame = filterForSingleRemaindingConfig(
        currentDataFrame,
        keyColumns,
        metricColumns,
        remainderConfig
      );

      let currentValues: string[] = [];
      const rem = this.remainderOptionList[indexRemainderOption].option;
      if (rem != undefined) {
        currentValues = rem.map((input) => input.model as any);
      }

      const remainderOptions: FormInput.IFormInput[] =
        this.calculateRemainderOptions(
          currentValues,
          currentDataFrame,
          keyColumns,
          metricColumns,
          remainderConfig
        );
>>>>>>> 421a19a905f9dd4260a20b3064e6c93b734e36fb

    // -----------------------------------------------------

    // ----------------------Getter-------------------------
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
<<<<<<< HEAD

    /**
     * Getter for the available types of plots.
     *
     * @returns the IFormInput with type of plot
     */
    get typeOfPlotOptions(): FormInput.IFormInput {
        return this.typeOfPlotInput;
=======
  }

  /**
     * Checks, whether a new RemainderConfig is necessary and if yes, pushes a new RemainderOption to the RemainderOptionList.
     */
  private spawnNewRemainderConfig(): void {
    const keyColumns: string[] = this.keyColumns;
    const metricColumns: string[] = this.metricColumns;
    if (this.dataFrame != undefined) {
      let currentDataFrame = this.dataFrame;
      const previousRemainderConfigs: RemainderConfig[] =
        this.previousRemainderConfigs;
      if (previousRemainderConfigs.length != 0) {
        currentDataFrame = filterForRemaindingConfigs(
          this.dataFrame,
          keyColumns,
          metricColumns,
          previousRemainderConfigs
        );
      }
      const remainderConfig = this.remainderConfigFromRemainderOptions(
        this.remainderOptionList[this.remainderOptionList.length - 1].option
      );
      currentDataFrame = filterForSingleRemaindingConfig(
        currentDataFrame,
        keyColumns,
        metricColumns,
        remainderConfig
      );
      const cases = toCases(currentDataFrame, keyColumns);
      let singleFinishedMaybeSpawnNew = true;
      for (const [key, value] of cases) {
        if (value.length > 1) {
          singleFinishedMaybeSpawnNew = false;
        }
      }
      if (singleFinishedMaybeSpawnNew) {
        let spawnNew = false;

        const allCurrentDataFrame = filterForRemaindingConfigs(
          this.dataFrame,
          keyColumns,
          metricColumns,
          this.currentRemainderConfigs
        );
        const casesAll = toCases(allCurrentDataFrame, keyColumns);
        for (const [key, value] of casesAll) {
          if (value.length > 1) {
            spawnNew = true;
          }
        }
        if (spawnNew) {
          this.remainderOptionList.push({ option: null });
          this.calculateCurrentRemainderOptions(
            this.remainderOptionList.length - 1
          );
        }
      }
>>>>>>> 421a19a905f9dd4260a20b3064e6c93b734e36fb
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

        for (let key of this.getFormData.keys()) {
            if (
                this.getFormData.get(key) == undefined ||
                this.getFormData.get(key) == ""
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
    private get getFormData(): Map<
        string,
        | string
        | number
        | boolean
        | string[]
        | number[]
        | boolean[]
        | DuplicateValueResolverResult
    > {
        const formData: Map<
            string,
            | string
            | number
            | boolean
            | string[]
            | number[]
            | boolean[]
            | DuplicateValueResolverResult
        > = new Map();

        if (this.dataFrame != undefined) {
            formData.set("", this.dataFrame.id);
        }
        formData.set(this.getNameInput.name, this.plotNameAlreadyExists());
        formData.set(this.typeOfPlotOptions.name, this.typeOfPlotOptions.model);

        for (const data of this.formInputs.default) {
            if (data.visible) {
                formData.set(data.name, data.model);
            }
        }

        for (const data of this.formInputs.otherMetrics) {
            if (data.visible) {
                formData.set(data.name, data.model);
            }
        }

        const duplicateValueResult = this.getDuplicateValueResult();
        formData.set("Duplicate value result", duplicateValueResult);

        return formData;
    }

    /**
     * Get user input duplicate resolver values.
     *
     * @returns the duplicate resolver result.
     */
    getDuplicateValueResult(): DuplicateValueResolverResult {
        var result: any[] = [];
        if (this.duplicateResolvers.model == "Remainder config") {
            for (const remainderOption of this.remainderOptionList) {
                const remConfig: RemainderConfig = {
                    entries: this.remainderConfigFromRemainderOptions(
                        remainderOption.option
                    ),
                };
                result.push(remConfig);
            }
        }
        return new DuplicateValueResolverResult(
            this.duplicateResolvers.model as any,
            result as any
        );
    }
    /**
     * Getter for the metric columns
     */
    private get metricColumns(): string[] {
        let metricColumns: string[] = [];

        for (const data of this.formInputs.otherMetrics) {
            if (data.visible) {
                metricColumns.push(data.model as any);
            }
        }
        return metricColumns;
    }

    /**
     * Getter for all currently specified remainder configs
     */
    private get currentRemainderConfigs(): RemainderConfig[] {
        let currentRemainderConfigs: RemainderConfig[] = [];
        for (const remainderOptions of this.remainderOptionList) {
            const remainderConfig = this.remainderConfigFromRemainderOptions(
                remainderOptions.option
            );
            currentRemainderConfigs.push({ entries: remainderConfig });
        }
        return currentRemainderConfigs;
    }

    /**
     * Getter for all previously configured remainder configs
     */
    private get previousRemainderConfigs(): RemainderConfig[] {
        let previousRemainderConfigs: RemainderConfig[] = [];
        for (let i = 0; i < this.remainderOptionList.length - 1; i++) {
            const remainderConfig = this.remainderConfigFromRemainderOptions(
                this.remainderOptionList[i].option
            );
            previousRemainderConfigs.push({ entries: remainderConfig });
        }
        return previousRemainderConfigs;
    }

    /**
     * Getter for the key columns
     */
    private get keyColumns(): string[] {
        let keyColumns: string[] = [];
        for (const data of this.formInputs.default) {
            if (data.visible) {
                keyColumns.push(data.model as any);
            }
        }
        return keyColumns;
    }

    /**
     * Getter, whether the remainder Configs result in a specification such that the data frame is resolved uniquely for
     */
    remainderConfigInputAccepted(): boolean {
        let isAccepted = true;
        const keyColumns = this.keyColumns;
        const metricColumns: string[] = this.metricColumns;
        const currentRemainderConfigs: RemainderConfig[] =
            this.currentRemainderConfigs;
        let filteredDataFrame: api.DataFrame | null = this.dataFrame;
        if (this.dataFrame != undefined) {
            filteredDataFrame = filterForRemaindingConfigs(
                this.dataFrame,
                keyColumns,
                metricColumns,
                currentRemainderConfigs
            );
        }
        if (filteredDataFrame != undefined && this.dataFrame != undefined) {
            const cases = toCases(filteredDataFrame, keyColumns);
            for (const [key, value] of cases) {
                if (value.length > 1) {
                    isAccepted = false;
                }
            }
            if (cases.size < toCases(this.dataFrame, keyColumns).size) {
                isAccepted = false;
            }
        } else {
            isAccepted = false;
        }
        return isAccepted;
    }

    /**
     * Checks if config alert should be shown to user.
     */
    remainderConfigAlertVisible(): boolean {
        if (this.formInputs.default[0] != undefined) {
            return this.formInputs.default[0].visible;
        }
        return false;
    }
}
</script>
